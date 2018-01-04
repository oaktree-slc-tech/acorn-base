import re

from django.core.validators import RegexValidator
from django.utils.deconstruct import deconstructible



@deconstructible
class RelativeURLValidator(RegexValidator):
	'''	Regular expression validator capable of validating relative URLs
	'''
	ul = '\u00a1-\uffff' # unicode letters range (must not be a raw string)
	regex = re.compile(
		r'(?:[/?#][^\s]*)?' # resource path 
		r'\Z', re.IGNORECASE)
	message = 'Enter a valid relative URL.'

	def __init__(self, *args, **kwargs):
		super(RelativeURLValidator, self).__init__(*args, **kwargs)
