import sys, logging, json, datetime
from django.test import Client, TestCase, SimpleTestCase

from .helpers import create_token, gsetting, hex2rgb
from .test import GuruBaseTestCase


class GuruLabsHelperTests(SimpleTestCase):
	'''	Unit tests for Guru Labs helper functions
	'''

	def test_hex2rgb(self):
		'''	Test conversion of hex strings to RGB triplets
		'''
		# Traditional hex codes
		self.assertEqual(hex2rgb('#ffffff'), (255, 255, 255))
		self.assertEqual(hex2rgb('ffffff'), (255, 255, 255))
		self.assertEqual(hex2rgb('#ffffffffffff'), (65535, 65535, 65535))
		self.assertEqual(hex2rgb('ffffffffffff'), (65535, 65535, 65535))
		
		# CSS short hex codes
		self.assertEqual(hex2rgb('0'), (0, 0, 0))
		self.assertEqual(hex2rgb('#999'), (153, 153, 153))
		self.assertEqual(hex2rgb('999'), (153, 153, 153))
		self.assertEqual(hex2rgb('#fff'), (255, 255, 255))
		self.assertEqual(hex2rgb('fff'), (255, 255, 255))
		
		# Invalid CSS code
		self.assertRaises(ValueError, hex2rgb, create_token(50))