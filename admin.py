import json, sys, datetime, traceback
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse, HttpResponseBadRequest

from django.db.models import Q

from django.core.urlresolvers import reverse

from django.views.decorators.cache import never_cache
from django.views.defaults import permission_denied, page_not_found, server_error

from .helpers import parse_request
from .errors import OperationError, AuthError, ConfigurationError, ConnectionError, ParseError
from .errors import operation_error
from .views import bad_request, object_lookup

import guru.apisettings


# Helper methods

def update_data(data, robject, object_message=None, response={}, **kwargs):

	try:
		# Update multiple fields
		if 'updates' in data.keys():
			for update in data.get('updates', []):
				robject.updateData(
					update.get('field'), update.get('value'), **kwargs)
				robject.save()

		# Update single field
		else:
			robject.updateData(data.get('field'), data.get('value'), **kwargs)
			robject.save()

		if object_message: object_message(response)

		# Save changes, report status back to client
		response[guru.apisettings.API_STATUS] = guru.apisettings.API_SUCCESS
		return HttpResponse(json.dumps(response))

	except OperationError as err: return operation_error(err, response)
	except: response['error'] = 'Unable to update the specified field'
	
	return HttpResponseBadRequest(json.dumps(response))


def operation_results(response, status, operation=None):
	'''Return operation status'''
	if operation: response[guru.apisettings.API_OP] = operation
	response[guru.apisettings.API_STATUS] = status
	return HttpResponse(json.dumps(response))


# Custom Model Admins - SearchModelAdmin, RestModelAdmin

class GuruModelAdmin(admin.ModelAdmin):

	@property
	def app_label(self): return self.model._meta.app_label.lower()

	@property
	def model_label(self): return self.model._meta.object_name.lower()

	@property
	def app_model_labels(self): return self.app_label, self.model_label


class SearchModelAdmin(GuruModelAdmin):
	'''Provides a Django model admin which can be querried over a REST-like API.
		Designed to be consumed via the jQuery UI autocomplete plugin.'''

	def searchUrls(self):
		return patterns('',
			url(r'^search/json/$',
				self.admin_site.admin_view(self.objectLookup),
				name='%s-%s-lookup' % self.app_model_labels),
		)

	def objectLookupQuery(self, search_terms):
		raise OperationError('Object search query undefined',
			error_code='Query-Undefined',
			user_message='The search query for this admin view has '
				+ 'not been defined. Override this method to provide a lookup '
				+ 'query for the model attached to this view.',
				http_code=500)

	def objectData(self, object):
		raise OperationError('Object data transform undefined',
			error_code='Transform-Undefined',
			user_message='The object data transformation for this admin view has '
				+ 'not been defined. Ovveride this method to a data transformation method '
				+ 'specific to the model attached to this view. The transform method must '
				+ 'provide a valid id property and a valid label.')

	def objectLookup(self, request, lookupQuery=None, objectData=None):
		'''Search the model attached to the view, return a JSON array of values which match
			the admin lookupQuery. The returned data is converted to a format suitable for
			use with jQuery autocomplete by the objectData method'''

		response = {}
		if not lookupQuery: lookupQuery = self.objectLookupQuery
		if not objectData: objectData = self.objectData

		return object_lookup(request, lookupQuery, objectData)

	def get_urls(self):
		urls = super(SearchModelAdmin, self).get_urls()
		search_urls = self.searchUrls()
		return search_urls + urls


class RestModelAdmin(GuruModelAdmin):

	def restUrls(self):
		return patterns('',
			url(r'^create/$',
				self.admin_site.admin_view(never_cache(self.createObject)),
				name='%s-%s-create' % self.app_model_labels),
			url(r'^(?P<objectid>.+)/update/$', 
				self.admin_site.admin_view(never_cache(self.updateObject)),
				name='%s-%s-update' % self.app_model_labels),
		)

	def createNewObject(self):
		raise OperationError('Object create method undefined',
			error_code='Method-Undefined',
			user_message='The create method for this admin view has '
				+ 'not been defined. Override this method to provide a create method '
				+ 'for the model attached to this view. The method should provide '
				+ 'default values for required fields.',
				http_code=500)

	def restApiMethod(self, api_method, response):
		try: return api_method()
		except OperationError as err: return operation_error(err, response)
		except Exception as err: return operation_error(OperationError(err.message), response)

	def createObject(self, request, response={}):

		if request.method == 'POST':

			def api_method():
				
				# Parse request body
				cdata = parse_request(request.body)
				if cdata.get('create'):

					# Create article page'
					gobject = self.createNewObject()

					# Add API points
					response['pk'] = gobject.pk
					response['href'] = reverse(
							'admin:%s-%s-update' % self.app_model_labels,
							args=(gobject.pk,))
					# Add API instance Urls
					if hasattr(self, 'instanceApiUrls'):
						if callable(getattr(self, 'instanceApiUrls')):
							response.update(self.instanceApiUrls(self, gobject))
					response['operation'] = 'create-%s' % self.model._meta.object_name
					return update_data(cdata, gobject, response=response)

			return self.restApiMethod(api_method, response)

		return bad_request(request)

	def updateObject(self, request, objectid, response={}):

		# Retrieve object reference
		try: gobject = self.model.objects.get(pk=objectid)
		except self.model.DoesNotExist: return page_not_found(request)

		if request.method == 'POST':

			def api_method():
				cdata = parse_request(request.body)
				# Update properties
				if cdata.get('update'):
					return update_data(cdata, gobject, response=response)
				# Remove from database
				elif cdata.get('remove'):
					gobject.delete()
					response['operation'] = 'delete-%s' % self.model._meta.object_name
					return operation_results(response, 'success')

			return self.restApiMethod(api_method, response)

		return bad_request(request)

	def get_urls(self):
		urls = super(RestModelAdmin, self).get_urls()
		rest_urls = self.restUrls()
		return rest_urls + urls