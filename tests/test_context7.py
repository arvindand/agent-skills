"""Exercise the Context7 wrapper without credentials or network access."""

import contextlib
import importlib.util
import io
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/context7/scripts/context7.py'
spec = importlib.util.spec_from_file_location('context7_wrapper', SCRIPT)
context7 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context7)


class RequestTests(unittest.TestCase):
    def test_response_is_bounded_and_request_has_a_timeout(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'documentation'
        with patch.object(context7, 'urlopen', return_value=response) as request:
            self.assertEqual(context7.make_request('https://context7.com/example'), 'documentation')
        self.assertEqual(request.call_args.kwargs['timeout'], context7.REQUEST_TIMEOUT)
        response.__enter__.return_value.read.assert_called_once_with(context7.MAX_RESPONSE_BYTES + 1)

    def test_credentials_are_only_sent_on_the_initial_request(self):
        with patch.object(context7, 'API_KEY', 'sample'), patch.object(context7, 'urlopen') as request:
            request.return_value.__enter__.return_value.read.return_value = b'ok'
            context7.make_request('https://context7.com/example')
        first = request.call_args.args[0]
        self.assertEqual(first.get_header('Authorization'), 'Bearer sample')
        redirected = HTTPRedirectHandler().redirect_request(
            first, None, 302, 'Moved', {}, 'https://other.example/docs')
        self.assertIsNone(redirected.get_header('Authorization'))

    def test_search_and_context_use_encoded_parameters(self):
        with patch.object(context7, 'make_request', return_value='{"results":[]}') as call, \
                contextlib.redirect_stdout(io.StringIO()):
            context7.search_library('a & b')
            url = urlsplit(call.call_args.args[0])
            self.assertEqual(url.path, '/api/v2/libs/search')
            self.assertEqual(parse_qs(url.query), {'libraryName': ['a & b'], 'query': ['a & b']})
            context7.fetch_docs('/org/project&x=1', 'a + b', 'info')
            url = urlsplit(call.call_args.args[0])
            self.assertEqual(url.path, '/api/v2/context')
            self.assertEqual(parse_qs(url.query), {
                'libraryId': ['/org/project&x=1'], 'query': ['a + b concepts and guides'], 'type': ['txt']})

    def test_oversized_response_fails_with_actionable_message(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'x' * (context7.MAX_RESPONSE_BYTES + 1)
        with patch.object(context7, 'urlopen', return_value=response):
            self.assert_failure('narrow the query')

    def test_network_failures_exit_cleanly(self):
        cases = [
            (TimeoutError('request timed out'), 'timed out'),
            (URLError('offline'), 'offline'),
            (HTTPError('https://context7.com/example', 429, 'Too Many Requests', {}, None), 'Rate limited'),
            (HTTPError('https://context7.com/example', 302, 'Moved', {}, None), 'moved or been renamed'),
        ]
        for error, message in cases:
            with self.subTest(error=error), patch.object(context7, 'urlopen', side_effect=error):
                self.assert_failure(message)

    def assert_failure(self, message):
        output = io.StringIO()
        with contextlib.redirect_stderr(output), self.assertRaises(SystemExit) as failure:
            context7.make_request('https://context7.com/example')
        self.assertEqual(failure.exception.code, 1)
        self.assertIn(message, output.getvalue())


if __name__ == '__main__':
    unittest.main()
