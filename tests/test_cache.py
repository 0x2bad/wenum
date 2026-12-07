import unittest

from wenum.externals.reqresp.cache import HttpCache


class HttpCacheTest(unittest.TestCase):

    def setUp(self):
        self.cache = HttpCache()

    def test_duplicate_url(self):
        url = "http://localhost/test"

        self.assertFalse(self.cache.check_cache(url))
        self.assertTrue(self.cache.check_cache(url))

    def test_lookup_without_update(self):
        url = "http://localhost/test"

        self.assertFalse(self.cache.check_cache(url, update=False))
        self.assertFalse(self.cache.check_cache(url))
        self.assertTrue(self.cache.check_cache(url, update=False))

    def test_cache_category_isolation(self):
        url = "http://localhost/test"

        self.assertFalse(self.cache.check_cache(url))
        self.assertFalse(self.cache.check_cache(url, cache_type="recursion"))
        self.assertTrue(self.cache.check_cache(url))
        self.assertTrue(
            self.cache.check_cache(url, cache_type="recursion")
        )


if __name__ == "__main__":
    unittest.main()