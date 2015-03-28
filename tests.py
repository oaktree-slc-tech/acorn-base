import sys, logging, json, datetime
from django.test import Client, TestCase, SimpleTestCase

from .helpers import create_token, gsetting, hex2rgb, rgb2hex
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

	def test_rgb2hex(self):
		''' Test conversion of RGB triplets to hex strings
		'''
		self.assertEqual(rgb2hex((0, 120, 193)).upper(), '#0078C1')
		self.assertEqual(rgb2hex((0, 96, 154)).upper(), '#00609A')
		self.assertEqual(rgb2hex((0, 60, 96)).upper(), '#003C60')
		self.assertEqual(rgb2hex((173, 215, 112)).upper(), '#ADD770')
		self.assertEqual(rgb2hex((126, 177, 50)).upper(), '#7EB132')
		self.assertEqual(rgb2hex((101, 142, 40)).upper(), '#658E28')
		self.assertEqual(rgb2hex((0, 0, 0)).upper(), '#000000')
		self.assertEqual(rgb2hex((255, 255, 255)), '#ffffff')
		self.assertEqual(rgb2hex((153, 153, 153)), '#999999')
		self.assertRaises(ValueError, rgb2hex, create_token(6))
		self.assertRaises(ValueError, rgb2hex, (0, 0))
		self.assertRaises(ValueError, rgb2hex, (255, 255, 255, 255))