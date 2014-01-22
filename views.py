import json

from django.http import HttpResponse, HttpResponseBadRequest
from django.template import Context, RequestContext, loader, Template, TemplateDoesNotExist

from django.views.generic.base import View
from django.views.defaults import permission_denied, page_not_found, server_error

from django.forms.models import model_to_dict

from .helpers import parse_request, operation_results
from .errors import OperationError, AuthError, ConfigurationError, ConnectionError, ParseError
from .errors import operation_error

import guru.apisettings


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


# REST Views - Guru API

class GuruApiRestView(View):
	'''Provide API access points to retrieve JSON encoded model data,
		update/modify, or delete a model instance

		POST : Returns a 400 error, creating models should be done with
			a dedicated view at a create URL
		GET : Retrieve a JSON encoded version of the model data
		DELETE : Remove the object from the database
	'''
	model = None
	model_objectid_fieldname = None
	
	modelform = None

	def getObject(self, objectid):
		return self.model.objects.get(**{ self.model_objectid_fieldname : objectid })

	def get(self, request, objectid):

		try: gobject = self.getObject(objectid)
		except self.model.DoesNotExist: return page_not_found(request)

		return HttpResponse(json.dumps(model_to_dict(gobject)))

	def put(self, request, objectid):

		response = {}

		try:
			# Parse request, retrieve parameters
			udata = parse_request(request.body)

			# Retrieve object from database
			try: gobject = self.getObject(objectid)
			except self.model.DoesNotExist: return page_not_found(request)

			# Validate model input, update user on outcome
			forminstance = self.modelform(udata, instance=gobject)
			if forminstance.is_valid():
				forminstance.save()
				return operation_results({}, guru.apisettings.API_SUCCESS,
					guru.apisettings.API_OBJECT_UPDATE)

			# Invalid form data, notify user
			else:
				return HttpResponse(
					json.dumps(dict(forminstance.errors.items())), 
					status_code=400)

		except OperationError as err: return operation_error(err, response)
		except Exception as err: return operation_error(OperationError(err.message), response)

	def delete(self, request, objectid):

		# Retrieve object
		try: object = self.getObject(objectid)
		except self.model.DoesNotExist: return page_not_found(request)

		# Remove object
		goboject.delete()
		return operation_results({}, guru.apisettings.API_SUCCESS,
			guru.apisettings.API_OBJECT_DELETE)