import six
from ..errors import OperationError
from .base import register

from ..helpers.utils.conversion import size_string as util_size_string


@register.filter
def size_string(val, *args, **kwargs):
	return util_size_string(val)