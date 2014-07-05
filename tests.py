"""
This file demonstrates writing tests using the unittest module. These will pass
when you run "manage.py test".

Replace this with more appropriate tests for your application.
"""

from django.test import TestCase
from . import unittest
import mock

class GuruBaseTestCase(TestCase):
	'''	Base class which can be used for creating Django unit and integration tests
	'''

	def mockRequest(self, superuser=False):
		'''	Create a mock request object which can be used to unit test views
		'''
		mock_request = mock.MagicMock()
		mock_request.user = mock.Mock()
		mock_request.user.is_superuser = mock.Mock()
		mock_request.user.is_superuser.return_value = superuser
		mock_request.session = {}
		return mock_request
