import logging

import django.forms as forms

logger = logging.getLogger(__name__)


EMPTY_FILTER_VALUES = (None, '')


def django_querystring_filter_transform(key, val, separator=','):
	'''	Transform the values of a Django querystring to a format that can be
		used by a filter form.

		1. For items encoded as an array, return the array.
		2. For items encoded as a single value, return as a comma separated list.
		3. For single values, return the value
	'''
	# Query value encoded as an array, return in format provided by query dict
	if '[]' in key and isinstance(val, (tuple, list)):
		return key.replace('[]', ''), val

	# Query value encoded as an array which needs to be converted to a string
	elif isinstance(val, (tuple, list)):
		if len(val) > 1: return key, separator.join(val)
		else: return key, val[0]

	# Single query value
	return key, val


def filterform_empty_value(val, empty_values=EMPTY_FILTER_VALUES):
	'''	Returns True if the provided value is in the empty_values iterator.
		False otherwise.
	'''
	if isinstance(val, (tuple, list)):
		return len(val) == 0

	return val in empty_values