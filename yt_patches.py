# -*- coding: utf-8 -*-
"""yt-dlp 补丁：抖音 x-secsdk-web-signature（上游 PR #17826，尚未合并）。

抖音网页详情接口 2026 年起要求访客 cookie + x-secsdk-web-signature 签名，
上游 yt-dlp 会报 “Fresh cookies (not necessarily logged in) are needed”。
这个补丁按 PR #17826 的实现：
  1. 请求 https://www.douyin.com/ttwid/register 自动注册访客 ttwid；
  2. 补一个随机的 passport_csrf_token；
  3. 用 uifid + 时间戳 + 固定 salt 计算 md5 签名，带在 query 里。

yt-dlp 升级后如果上游已修复，这里会自动跳过（检测到同名方法就不打补丁）。
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import uuid


def _patch_douyin() -> bool:
    try:
        from yt_dlp.extractor.tiktok import DouyinIE
        from yt_dlp.utils import ExtractorError, traverse_obj
    except Exception:  # noqa: BLE001 - yt-dlp 结构变化时静默跳过
        return False

    if (hasattr(DouyinIE, "check_and_get_required_cookies")
            or getattr(DouyinIE, "_SEC_SALT", None)):
        return True  # 上游已经修复

    DouyinIE._SEC_SALT = "A96D855A08C0A9707F8BEF0D9A527E4E"
    DouyinIE._REQUIRED_COOKIES = ["passport_csrf_token", "ttwid"]
    DouyinIE._AID = 6383  # aweme_general
    DouyinIE._CSRF = uuid.uuid4().hex

    def _get_ttwid(self):
        self._request_webpage(
            f"{self._WEBPAGE_HOST}ttwid/register", None,
            data=json.dumps({"aid": self._AID, "service": "www.douyin.com"}).encode(),
            headers={"content-type": "application/json"})
        cookie = self._get_cookies(self._WEBPAGE_HOST).get("ttwid")
        return cookie.value if cookie else None

    def check_and_get_required_cookies(self):
        for name in self._REQUIRED_COOKIES:
            if self._get_cookies(self._WEBPAGE_HOST).get(name):
                continue
            if name == "ttwid":
                cookie = self._get_ttwid()
            else:
                cookie = self._CSRF
            if not cookie:
                raise ExtractorError("Unable to generate required cookies")
            self._set_cookie(".douyin.com", name, cookie)

    def _get_uifid(self):
        names = ("uifid", "uifid_temp", "uifidtemp", "UIFID", "UIFID_TEMP", "UIFIDTEMP")
        uifid = traverse_obj(self._get_cookies(self._WEBPAGE_HOST),
                             (names, "value"), get_all=False)
        if not uifid:
            response = self._request_webpage(self._WEBPAGE_HOST, None)
            return response.headers.get("x-tt-trace-host")
        return uifid

    def _sign_query(self, query):
        uifid = self._get_uifid()
        timestamp = str(int(time.time()))
        payload = {**query, "uifid": uifid, "timestamp": timestamp}
        encoded = urllib.parse.urlencode(payload)
        signature = hashlib.md5(
            f"{uifid}_{timestamp}_{self._SEC_SALT}_{encoded}".encode(),
            usedforsecurity=False).hexdigest()
        return {**payload, "x-secsdk-web-signature": signature}

    def _get_aweme_detail(self, video_id):
        return traverse_obj(self._download_json(
            "https://www.douyin.com/aweme/v1/web/aweme/detail/", video_id,
            "Downloading web detail JSON", "Failed to download web detail JSON",
            query=self._sign_query({"aweme_id": video_id, "aid": self._AID}),
            fatal=False), ("aweme_detail", {dict}))

    def _real_extract(self, url):
        video_id = self._match_id(url)
        self.check_and_get_required_cookies()
        detail = self._get_aweme_detail(video_id)
        if not detail:
            raise ExtractorError(
                "Fresh cookies (not necessarily logged in) are needed",
                expected=not self._get_cookies(self._WEBPAGE_HOST).get("s_v_web_id"))
        return {**self._parse_aweme_video_app(detail),
                "http_headers": {"Referer": self._WEBPAGE_HOST}}

    DouyinIE._get_ttwid = _get_ttwid
    DouyinIE.check_and_get_required_cookies = check_and_get_required_cookies
    DouyinIE._get_uifid = _get_uifid
    DouyinIE._sign_query = _sign_query
    DouyinIE._get_aweme_detail = _get_aweme_detail
    DouyinIE._real_extract = _real_extract
    return True


def apply() -> bool:
    return _patch_douyin()
