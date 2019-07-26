from ..errors import OperationError
from .base import register


@register.filter
def template_add(val, arg):
	'''	Add the value and argument
	'''
	return int(val) + int(arg)


@register.filter
def template_subtract(val, arg):
	'''	Subtract the value and argument
	'''
	return int(val) - int(arg)


@register.filter
def template_subtract_positive(val, arg):
	'''	Subtract the value and argument. For values less than 0, return 0.
		@input val (int)
		@input arg (int)
		@return val - arg if > 0 else 0
	'''
	result = int(val) - int(arg)
	return result if result > 0 else 0


@register.filter
def template_divide(val, arg):
	'''	Divide the value and the argument. If unable to divide, returns None.

		@returns float or None: value divided by argument. 
	'''
	try: return float(val)/float(arg)
	except (ValueError, ZeroDivisionError):
		return None


@register.filter
def template_multiply(val, arg):
	'''	Multiply the value and the argument.

		@returns float
	'''
	return float(val)*float(arg)

