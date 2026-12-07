import copy
import json
import os
from collections import defaultdict
from typing import Optional
from threading import RLock

from wenum.externals.reqresp.CachedResponse import CachedResponse
from wenum.fuzzobjects import FuzzResult, FuzzType


class HttpCache:
    """
    Tracks previously enqueued requests and URLs to prevent duplicate
    requests, redirects, plugin processing, and recursive discovery.
    """

    cache_dir = None
    __cache_dir_map = {}

    def __init__(self, cache_dir: Optional[str] = None):
        self.__cache_map = defaultdict(set)
        self.__request_cache = set()
        self.__cache_lock = RLock()

        if cache_dir:
            self.load_cache_dir(cache_dir)

    def check_cache(
        self,
        url_key: str,
        cache_type: str = "processed",
        update: bool = True,
    ) -> bool:
        """
        Check whether a URL exists in the specified cache category.

        Returns True if the URL was already cached, otherwise False.
        When update is True, register the URL in the specified category.
        """
        with self.__cache_lock:
            cached = cache_type in self.__cache_map.get(url_key, set())

            if update:
                self.__cache_map[url_key].add(cache_type)

            return cached

    def check_request_cache(
        self,
        fuzz_result: FuzzResult,
        update: bool = True,
    ) -> bool:
        """
        Check whether an identical HTTP request has already been cached.

        The full URL and serialized HTTP request distinguish requests
        with different methods, paths, query parameters, headers,
        cookies, or request bodies.

        The URL is also registered in the processed URL cache to preserve
        existing redirect and plugin cache behavior.

        Returns True if the request was already cached, otherwise False.
        """
        url = fuzz_result.url
        request_key = (url, fuzz_result.history.raw_request)

        with self.__cache_lock:
            cached = request_key in self.__request_cache

            if update:
                self.__request_cache.add(request_key)
                self.__cache_map[url].add("processed")

            return cached

    def get_object_from_object_cache(
        self,
        fuzz_result: FuzzResult,
        key=False,
    ) -> Optional[FuzzResult]:
        """
        Return an entry from the persistent response cache based on
        the provided FuzzResult or explicit cache key.
        """
        if not self.cache_dir:
            return None

        if key is False:
            key = fuzz_result.history.to_cache_key()

        return self._fuzz_result_from_cache(key, fuzz_result)

    def load_cache_dir(self, directory: str) -> None:
        """
        Load a persistent response cache into the runtime.

        Cached responses are processed through the normal queues
        without requiring an additional HTTP request.
        """
        if not os.path.isdir(directory):
            return

        cache_file = os.path.join(directory, "cache.json")

        if not os.path.isfile(cache_file):
            return

        self.cache_dir = directory

        with open(cache_file, "rb") as cache_data:
            self.__cache_dir_map = json.load(cache_data)

    def _fuzz_result_from_cache(
        self,
        key: str,
        fuzz_result: FuzzResult,
    ) -> FuzzResult | None:
        if key not in self.__cache_dir_map:
            return None

        cached = self.__cache_dir_map[key]
        res_copy = copy.deepcopy(fuzz_result)
        res_copy.item_type = FuzzType.RESULT

        res_copy.lines = cached["lines"] if cached["lines"] is not None else 0
        res_copy.words = cached["words"] if cached["words"] is not None else 0
        res_copy.chars = cached["chars"] if cached["chars"] is not None else 0

        body = None

        if "body" in cached and cached["body"] is not None:
            body = os.path.join(self.cache_dir, "body", cached["body"])

        header = cached.get("headers", None)

        response = CachedResponse(
            "https" if "https" in key else "http",
            cached["status"],
            body=body,
            header=header,
            length=cached["chars"],
        )

        res_copy.history._request.response = response

        return res_copy