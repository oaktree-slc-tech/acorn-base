import six
from ..errors import OperationError
from .base import register

from ..helpers.utils.conversion import size_string as util_size_string


@register.filter
def size_string(val, *args, **kwargs):
	'''	Return a human readable HTML size string from a bytes input value
	'''
	return util_size_string(val)