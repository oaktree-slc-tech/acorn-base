import six
from six.moves import range as iter_range

from ..errors import OperationError
from .base import register


@register.filter
def template_xrange(val, step=1):
	'''	Generate a xrange which can be used for iteration from inside a template.
		@input val (int or str): The xrange value can be either a string or an integer.
			String values may specify the stop index, or may specify a range. Examples: '1', '15',
			'1:10', '5:10'. In cases where a range is provided, the upper and lower bound should be
			separated by a colon (:).
		@input step (int, default=1): The step value which should be used for the iteration

		@returns xrange iterator
	'''

	# Range specified
	if isinstance(val, six.string_types) and ':' in val:
		start, stop = val.split(':')[:2]
		
		# Ensure that both a start and stop value are provided
		if start == '' or stop == '':
			raise OperationError(
				'Invalid range range values: %r to %r, both a start and stop index must be specified.' % (start, stop))

		# Ensure that the stop value is larger than the start value
		start, stop = int(start), int(stop)
		if start > stop and int(step) > 0:
			raise OperationError(('Invalid range %r to %r and step %r values, stop index must be greater than the start index '
					+ 'if the step index is greater than 0')
				% (start, stop, step))
		elif start < stop and int(step) < 0:
			raise OperationError(('Invalid range %r to %r and step %r values, the stop index must be smaller than the start index '
				+ 'if attempting to iterate over the range backwards (step less than 0)')
				% (start, stop, step))

	# Only stop index specified
	else:
		start, stop = 0, int(val)
		if step < 0:
			raise OperationError(('Invalid step value %r, a range must be specified if attempting to iterate backwards '
				+ '(step less than 0)') % step)

	return iter_range(start, stop, int(step))