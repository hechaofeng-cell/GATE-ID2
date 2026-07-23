import pytest
import requests


def test_invalid_leading_dot_hostname() -> None:
    """
    SWE-bench Verified: psf__requests-5414

    不发送网络请求，只测试 URL 的准备过程。
    """

    with pytest.raises(
        requests.exceptions.InvalidURL,
        match="invalid label",
    ):
        requests.Request(
            method="GET",
            url="http://.example.com",
        ).prepare()