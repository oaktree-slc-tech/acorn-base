'''	Utilities to help create Django database queries
'''

from django.db.models import Q


def dict2_OR_query(params, query=None):
	'''	Create an OR search query from the provided parameter dictionary. The dictionary should
		have the query key indexed to the query value. If a minus is included in the
		query (dict) key, the condition will be negated.

		@returns query object
	'''
	if not params:
		raise ValueError('Invalid query dictionary. Dictionary must contain at least one parameter and value.')

	for qkey, qval in params.items():

		# Create base query condition
		qparams = { qkey: qval }
		_q = Q(**{ qkey.replace('-', ''): qval })

		# Create initial query object
		if query is None:
			query = ~_q if '-' in qkey else _q

		# Add OR to query condition
		else:
			query |= ~_q if '-' in qkey else _q

	return query