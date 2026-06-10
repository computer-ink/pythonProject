"""
基础爬虫通用函数模块
提供请求页面、解析HTML、文本清洗、文件下载等通用功能，
供各具体爬虫实现继承或直接调用。
"""

import hashlib
import json
import logging
import os
import random
import re
import time
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import urljoin, urlparse

import aiohttp
import requests
from bs4 import BeautifulSoup

#-------------------------------------------------------------------
#                            日志配置
#-------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("base_crawler")

#-------------------------------------------------------------------
#                            常量配置
#-------------------------------------------------------------------

# User-Agent 列表
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0",
]

# 默认请求超时时间
DEFAULT_TIMEOUT = 30

# 数据存储根目录
STORAGE_RAW_DIR = Path(__file__).resolve().parent.parent / "storage" / "raw"

# 请求间隔
DEFAULT_REQUEST_INTERVAL = 1.0


#-------------------------------------------------------------------
#                             请求头
#-------------------------------------------------------------------

def make_headers(referer: Optional[str] = None, extra: Optional[dict] = None) -> dict:
    """
    构建 HTTP 请求头，随机选择一个 User-Agent 模拟不同浏览器。
    Args:
        referer: 可选的 Referer 头，用于模拟来源页面。
        extra: 可选的自定义头部字典。
    Returns:
        dict: 请求头字典。
    """
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    }
    if referer:
        headers["Referer"] = referer
    if extra:
        headers.update(extra)
    return headers


#-------------------------------------------------------------------
#                             URL 工具
#-------------------------------------------------------------------

def validate_url(url: str) -> bool:
    """
    校验给定的 URL 是否合法（必须有 scheme 和 netloc）。
    Args:
        url: 待校验的 URL 字符串。
    Returns:
        bool: 合法返回 True，否则返回 False。
    """
    try:
        parsed = urlparse(url)
        return all([parsed.scheme in ("http", "https"), parsed.netloc])
    except Exception:
        return False


def get_domain(url: str) -> str:
    """
    从 URL 中提取域名（含 scheme）。
    Args:
        url: 完整 URL。
    Returns:
        str: 域名，例如 'https://www.example.com'。
    """
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


def is_same_domain(url1: str, url2: str) -> bool:
    """
    判断两个 URL 是否属于同一域名。
    Args:
        url1: 第一个 URL。
        url2: 第二个 URL。
    Returns:
        bool: 同域名返回 True。
    """
    return urlparse(url1).netloc == urlparse(url2).netloc


def make_filename_from_url(url: str, ext: str = ".html") -> str:
    """
    将 URL 转换为合法的文件名（取 MD5 哈希值，确保唯一且不包含非法字符）。
    Args:
        url: 原始 URL。
        ext: 文件扩展名，默认 '.html'。
    Returns:
        str: 安全的文件名。
    """
    url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()
    return f"{url_hash}{ext}"


#-------------------------------------------------------------------
#                             文本 清洗
#-------------------------------------------------------------------

def clean_text(text: str) -> str:
    """
    清洗文本：去除多余空白、换行、制表符，合并连续空格。
    Args:
        text: 原始文本。
    Returns:
        str: 清洗后的干净文本。
    """
    # 将换行、制表符等替换为空格
    text = re.sub(r"[\r\n\t]+", " ", text)
    # 合并连续空格
    text = re.sub(r"\s{2,}", " ", text)
    # 去除首尾空白
    text = text.strip()
    return text


def strip_html_tags(html: str) -> str:
    """
    去除 HTML 标签，只保留纯文本内容。
    Args:
        html: 包含 HTML 标签的字符串。
    Returns:
        str: 去除标签后的纯文本。
    """
    soup = BeautifulSoup(html, "lxml")
    return clean_text(soup.get_text())


#-------------------------------------------------------------------
#                             同步 请求
#-------------------------------------------------------------------

def fetch_page(
    url: str,
    method: str = "GET",
    headers: Optional[dict] = None,
    params: Optional[dict] = None,
    data: Optional[dict] = None,
    timeout: int = DEFAULT_TIMEOUT,
    encoding: Optional[str] = None,
    **kwargs: Any,
) -> requests.Response:
    """
    发送 HTTP 请求并获取响应（同步）。
    Args:
        url: 请求地址。
        method: HTTP 方法，默认 'GET'。
        headers: 自定义请求头，不传则自动生成。
        params: URL 查询参数。
        data: POST 请求体（dict 形式）。
        timeout: 超时时间（秒）。
        encoding: 强制指定响应编码，不传则自动检测。
        **kwargs: 其他 requests 库支持的参数。
    Returns:
        requests.Response: HTTP 响应对象。
    Raises:
        requests.RequestException: 请求失败时抛出。
    """
    if headers is None:
        headers = make_headers()

    logger.info("请求页面: %s %s", method, url)

    response = requests.request(
        method=method,
        url=url,
        headers=headers,
        params=params,
        data=data,
        timeout=timeout,
        **kwargs,
    )
    response.raise_for_status()

    if encoding:
        response.encoding = encoding
    elif response.encoding and response.encoding.lower() == "iso-8859-1":
        # 服务器未正确声明编码时，尝试自动检测
        apparent = response.apparent_encoding
        if apparent:
            response.encoding = apparent

    logger.info("请求成功: %s (状态码: %d, 大小: %d 字节)", url, response.status_code, len(response.content))
    return response


#-------------------------------------------------------------------
#                             异步 请求
#-------------------------------------------------------------------

async def async_fetch_page(
    url: str,
    method: str = "GET",
    headers: Optional[dict] = None,
    params: Optional[dict] = None,
    data: Optional[dict] = None,
    timeout: int = DEFAULT_TIMEOUT,
    encoding: Optional[str] = None,
    **kwargs: Any,
) -> tuple[int, str]:
    """
    发送 HTTP 请求并获取响应（异步），适用于高并发场景。
    Args:
        url: 请求地址。
        method: HTTP 方法，默认 'GET'。
        headers: 自定义请求头。
        params: URL 查询参数。
        data: POST 请求体。
        timeout: 超时时间（秒）。
        encoding: 强制编码。
        **kwargs: 其他 aiohttp 支持的参数。
    Returns:
        tuple[int, str]: (HTTP 状态码, 响应文本)。
    """
    if headers is None:
        headers = make_headers()

    logger.info("异步请求页面: %s %s", method, url)

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.request(
            method=method,
            url=url,
            params=params,
            data=data,
            timeout=aiohttp.ClientTimeout(total=timeout),
            **kwargs,
        ) as response:
            status = response.status
            text = await response.text(encoding=encoding)
            logger.info("异步请求成功: %s (状态码: %d)", url, status)
            return status, text


#-------------------------------------------------------------------
#                             HTML 解析
#-------------------------------------------------------------------

def parse_html(html: str, features: str = "lxml") -> BeautifulSoup:
    """
    将 HTML 字符串解析为 BeautifulSoup 对象。
    Args:
        html: HTML 文本。
        features: 解析器名称，默认 'lxml'（速度快），也可用 'html.parser'（标准库）。
    Returns:
        BeautifulSoup: 解析后的文档对象。
    """
    return BeautifulSoup(html, features)


def extract_text(soup: BeautifulSoup, selector: Optional[str] = None) -> str:
    """
    从 HTML 中提取纯文本内容。可指定 CSS 选择器提取特定区域。
    Args:
        soup: BeautifulSoup 对象。
        selector: 可选的 CSS 选择器，如 'div.article-content'。
    Returns:
        str: 清洗后的纯文本。
    """
    if selector:
        target = soup.select_one(selector)
        if target is None:
            logger.warning("未匹配到选择器: %s", selector)
            return ""
        return clean_text(target.get_text())
    return clean_text(soup.get_text())


def extract_links(soup: BeautifulSoup, base_url: Optional[str] = None) -> list[dict]:
    """
    提取页面中所有超链接的 href 和文本。
    Args:
        soup: BeautifulSoup 对象。
        base_url: 基础 URL，用于将相对路径转为绝对路径。
    Returns:
        list[dict]: 包含 'url' 和 'text' 键的字典列表。
    """
    links = []
    for tag in soup.find_all("a", href=True):
        href = tag["href"].strip()
        if base_url:
            href = urljoin(base_url, href)
        text = clean_text(tag.get_text())
        links.append({"url": href, "text": text})
    return links


def extract_images(soup: BeautifulSoup, base_url: Optional[str] = None) -> list[dict]:
    """
    提取页面中所有图片的 src 和 alt 属性。
    Args:
        soup: BeautifulSoup 对象。
        base_url: 基础 URL，用于将相对路径转为绝对路径。
    Returns:
        list[dict]: 包含 'src' 和 'alt' 键的字典列表。
    """
    images = []
    for tag in soup.find_all("img", src=True):
        src = tag["src"].strip()
        if base_url:
            src = urljoin(base_url, src)
        alt = tag.get("alt", "").strip()
        images.append({"src": src, "alt": alt})
    return images


#-------------------------------------------------------------------
#                              数据存储
#-------------------------------------------------------------------

def save_raw_data(
    data: Any,
    filename: str,
    subdir: str = "",
    as_json: bool = False,
) -> str:
    """
    将原始数据保存到 storage/raw 目录下。
    Args:
        data: 要保存的数据  (文本 | 可JSON序列化的对象)。
        filename: 文件名。
        subdir: 子目录名。
        as_json: 是否以 JSON 格式保存。
    Returns:
        str: 保存后的完整文件路径。
    """
    save_dir = STORAGE_RAW_DIR / subdir
    save_dir.mkdir(parents=True, exist_ok=True)
    filepath = save_dir / filename

    if as_json:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(str(data))

    logger.info("数据已保存: %s", filepath)
    return str(filepath)


#-------------------------------------------------------------------
#                              文件下载
#-------------------------------------------------------------------

def download_file(
    url: str,
    save_path: Optional[str] = None,
    subdir: str = "downloads",
    headers: Optional[dict] = None,
    timeout: int = 60,
) -> str:
    """
    下载文件（图片、文档等）到本地存储。
    Args:
        url: 文件 URL。
        save_path: 自定义保存路径，不传则自动生成
        subdir: 子目录名（仅在自动生成路径时使用）
        headers: 自定义请求头。
        timeout: 下载超时时间
    Returns:
        str: 文件保存路径。
    """
    if headers is None:
        headers = make_headers()

    if save_path is None:
        # 从 URL 推断扩展名
        parsed = urlparse(url)
        path_part = parsed.path
        ext = os.path.splitext(path_part)[1] or ".bin"
        filename = make_filename_from_url(url, ext)
        save_path = str(STORAGE_RAW_DIR / subdir / filename)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    logger.info("下载文件: %s -> %s", url, save_path)

    response = requests.get(url, headers=headers, timeout=timeout, stream=True)
    response.raise_for_status()

    with open(save_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    logger.info("下载完成: %s (大小: %d 字节)", save_path, os.path.getsize(save_path))
    return save_path


#-------------------------------------------------------------------
#                              装饰器
#-------------------------------------------------------------------

def retry_request(
    max_retries: int = 3,
    backoff_factor: float = 2.0,
    retry_on: tuple = (requests.RequestException, aiohttp.ClientError),
) -> Callable:
    """
    请求重试装饰器：请求失败时自动重试，每次重试间隔递增。
    Args:
        max_retries: 最大重试次数。
        backoff_factor: 退避因子，等待时间为 factor^(retry_count) 秒。
        retry_on: 触发重试的异常类型元组。
    Returns:
        Callable: 装饰后的函数。
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except retry_on as e:
                    last_exception = e
                    if attempt < max_retries:
                        wait = backoff_factor**attempt
                        logger.warning(
                            "%s 失败 (第 %d/%d 次), %s 秒后重试...",
                            func.__name__,
                            attempt + 1,
                            max_retries,
                            wait,
                        )
                        time.sleep(wait)
            raise last_exception  # type: ignore[misc]

        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except retry_on as e:
                    last_exception = e
                    if attempt < max_retries:
                        wait = backoff_factor**attempt
                        logger.warning(
                            "%s 失败 (第 %d/%d 次), %s 秒后重试...",
                            func.__name__,
                            attempt + 1,
                            max_retries,
                            wait,
                        )
                        time.sleep(wait)
            raise last_exception  # type: ignore[misc]

        import asyncio

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper

    return decorator


def rate_limit(interval: float = DEFAULT_REQUEST_INTERVAL) -> Callable:
    """
    限速装饰器：确保两次请求之间至少间隔指定秒数。
    Args:
        interval: 最小间隔时间（秒）。
    Returns:
        Callable: 装饰后的函数。
    """

    def decorator(func: Callable) -> Callable:
        last_call = {"time": 0.0}

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            elapsed = time.time() - last_call["time"]
            if elapsed < interval:
                time.sleep(interval - elapsed)
            result = func(*args, **kwargs)
            last_call["time"] = time.time()
            return result

        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            import asyncio

            elapsed = time.time() - last_call["time"]
            if elapsed < interval:
                await asyncio.sleep(interval - elapsed)
            result = await func(*args, **kwargs)
            last_call["time"] = time.time()
            return result

        import asyncio

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper

    return decorator


#-------------------------------------------------------------------
#                             综合工具
#-------------------------------------------------------------------

def fetch_and_parse(
    url: str,
    selector: Optional[str] = None,
    **kwargs: Any,
) -> tuple[BeautifulSoup, Optional[str]]:
    """
    一键请求页面并解析为 BeautifulSoup，同时提取纯文本（可选）。
    Args:
        url: 页面 URL。
        selector: 可选的 CSS 选择器，用于提取特定区域文本。
        **kwargs: 传递给 fetch_page 的参数。
    Returns:
        tuple[BeautifulSoup, Optional[str]]: (解析后的文档, 提取的文本)。
    """
    response = fetch_page(url, **kwargs)
    soup = parse_html(response.text)
    text = extract_text(soup, selector) if selector else None
    return soup, text
