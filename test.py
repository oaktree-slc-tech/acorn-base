# Guru Labs - Base Test Case
import os, sys, logging, functools, logging, six

from . import unittest

if sys.version_info > (2, 7): from unittest import mock
else: import mock

import django
from django.test import TestCase, RequestFactory

from .helpers import encode_request_META_keyname

logger = logging.getLogger(__name__)


# Attach request factory headers

def attach_request_factory_headers(request, headers):
	'''	Attach a dictionary of headers to a request factory request

		@input request: Request object to which the headers should be attached
		@input headers (dict): Dictionary of headers and values to attach
	'''
	for headername, headerval in six.iteritems(headers):

		# Convert all header keys to META, add to request meta
		request.META[encode_request_META_keyname(headername)] = headerval


class AttachRequestFactoryHeadersMixin(object):
	'''	Mixin class which provides helpers to attach a dictionary of headers to a request
		factory request
	'''
	def attachRequestFactoryHeaders(self, request, headers):
		'''	Attach a dictionary of headers to a request factory request
		'''
		attach_request_factory_headers(request, headers)


# Temporary disconnect signals 

class mute_signals(object):
	'''	Temporarily disable and then restore any Django signals

		Args:
			*signals (django.dispatch.dispatcher.Signal): Django signals which should be muted

		Examples:
			
			```python
			with mute_signals(pre_init):
				user = User.objects.create(...)
			```
			
			```python
			@mute_signals(pre_save, post_save)
			class SomeFactory(object):
				...			
			```

			```python
			@mute_signals(post_save)
			def generate_users():
				...
			```

		(Adapted from FactoryBoy: https://github.com/FactoryBoy/factory_boy)
	'''

	def __init__(self, *signals):
		self.signals = signals
		self.paused = {}

	def __enter__(self):
		for signal in self.signals:
			logger.debug('mute_signals: Disabling signal handlers %r',
						 signal.receivers)

			# Note that we're using implementation details of
			# django.signals, since arguments to signal.connect()
			# are lost in signal.receivers
			self.paused[signal] = signal.receivers
			signal.receivers = []

	def __exit__(self, exc_type, exc_value, traceback):
		for signal, receivers in self.paused.items():
			logger.debug('mute_signals: Restoring signal handlers %r',
						 receivers)

			signal.receivers = receivers
			if django.VERSION[:2] >= (1, 6):
				with signal.lock:
					# Django uses some caching for its signals.
					# Since we're bypassing signal.connect and signal.disconnect,
					# we have to keep messing with django's internals.
					signal.sender_receivers_cache.clear()
		self.paused = {}

	def copy(self):
		return mute_signals(*self.signals)

	def __call__(self, callable_obj):
		
		@functools.wraps(callable_obj)
		def wrapper(*args, **kwargs):
			# A mute_signals() object is not reentrant; use a copy everytime.
			with self.copy():
				return callable_obj(*args, **kwargs)
		return wrapper


# Guru Base Test Case

class GuruBaseTestCase(TestCase):
	'''	Base class which can be used for creating Django unit and integration tests
	'''

	def setUp(self):
		''' Setup a request factory which can be used 
		'''
		self.requestfactory = RequestFactory()

	def mockRequest(self, superuser=False):
		'''	Create a mock request object which can be used to unit test views
		'''
		mock_request = mock.MagicMock()
		mock_request.user = mock.Mock()
		mock_request.user.is_superuser = mock.Mock()
		mock_request.user.is_superuser.return_value = superuser
		mock_request.session = {}
		return mock_request
