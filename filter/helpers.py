import django.forms as forms

EMPTY_FILTER_VALUES = (None, '')


def django_querystring_filter_transform(key, val, separator=','):
	'''	Transform the values of a Django querystring to a format that can be
		used by a filter form
	'''
	if isinstance(val, (tuple, list)):
		if len(val) > 1: return key, separator.join(val)
		else: return key, val[0]

	return key, val


def filterform_empty_value(val, empty_values=EMPTY_FILTER_VALUES):
	'''	Returns True if the provided value is in the empty_values iterator.
		False otherwise.
	'''
	return val in empty_values