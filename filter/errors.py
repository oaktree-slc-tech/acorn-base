from ..errors import ConfigurationError, OperationError


class InvalidFilterFormOperation(OperationError):
	''' Invalid filter form operation: incorrect, incomplete, or malformed query form parameters
		or an error occurred while processing a filter form action.
	'''
	