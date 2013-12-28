import json

from django.http import HttpResponse, HttpResponseBadRequest
from django.template import Context, RequestContext, loader, Template, TemplateDoesNotExist

from .helpers import parse_request
from .errors import OperationError, AuthError, ConfigurationError, ConnectionError, ParseError
from .errors import operation_error


# Generic Views

def bad_request(request, template_name='400.html'):
	'''400 error handler'''

	try:
		template = loader.get_template(template_name)
	except TemplateDoesNotExist:
		template = Template('<h1>Bad Request (400)</h1>')
	return HttpResponseBadRequest(template.render(Context({})))


# Search Views

def object_lookup(request, lookupQuery=None, objectData=None, response=None, **kwargs):

	if not response: response = {}
	try:			
		if request.method != 'POST': return bad_request(request)
		# Parse search request
		d = parse_request(request.body)
		# Search database
		results = lookupQuery(d, **kwargs)
		# Return search data
		response['results'] = map(objectData, results)
		return HttpResponse(json.dumps(response))

	except OperationError as err: return operation_error(err, response)
	except Exception as err: return operation_error(OperationError(err.message), response)