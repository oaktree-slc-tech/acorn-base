# Guru Labs - Base Test Case

from django.test import TestCase, RequestFactory
from . import unittest
import mock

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
