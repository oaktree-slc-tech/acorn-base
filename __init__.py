import sys

# Import unittest from standard library
if getattr(sys.version_info, 'major', sys.version_info[0]) >= 2 and \
	getattr(sys.version_info, 'minor', sys.version_info[1]) >= 7:
	import unittest
# Import unittest from Django
else: from django.utils import unittest