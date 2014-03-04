import json, sys, datetime, traceback, logging
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse, HttpResponseBadRequest

from django.db.models import Q

from django.core.urlresolvers import reverse

from django.views.decorators.cache import never_cache
from django.views.defaults import permission_denied, page_not_found, server_error

from django.shortcuts import render_to_response
from django.template import RequestContext

from secure.helpers import api_request

from .helpers import parse_request, operation_results, modeladmin_readonly_fields
from .errors import OperationError, AuthError, ConfigurationError, ConnectionError, ParseError
from .errors import operation_error
from .views import bad_request, object_lookup, GuruApiCreateView, GuruApiRestView

import guru.apisettings

logger = logging.getLogger(__name__)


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


# Custom Model Admins - SearchModelAdmin, RestModelAdmin

class GuruModelAdmin(admin.ModelAdmin):
	'''ModelAdmin base blass for Guru Labs admin structures. The GuruModelAdmin
		provides convenience properties and methods which make it easier to create
		complex admin applications.

		### Application and Model Labels
		app_label: Model application label
		model_label: Model label
		app_model_labels: Returns a tuple of both the app_label and the model label

		The app_model_labels are useful for creating URL structures that are
		specific to a particular model, allowing for the same GuruModelAdmin structure
		to be reused. By convention, URL names follow the convention:

		'%s-%s-urlname' % self.app_model_labels

		### Django Admin Object Row HTML
		The GuruModelAdmin includes a custom view to add items to the Django admin
		asynchronously using JavaScript. See the documentation for objectRowHtml
		below for more information.
	'''

	objectid_fieldname = 'pk'
	object_changeform = 'admin/guru/objectmanagementform.html'
	objectrow_template = 'admin/guru/objectrow.html'

	def get_urls(self):
		urls = super(GuruModelAdmin, self).get_urls()
		guru_urls = patterns('',
			url(r'^(?P<objectid>.+)/admin/managementform/$', 
				self.admin_site.admin_view(never_cache(self.objectManagementForm)),
				name='%s-%s-object-changeform' % self.app_model_labels),
			url(r'^(?P<objectid>.+)/admin/objectrow/$', 
				self.admin_site.admin_view(never_cache(self.objectRowHtml)),
				name='%s-%s-objectrow' % self.app_model_labels),
		)
		return guru_urls + urls

	def objectManagementForm(self, request, objectid):
		return self.objectRowHtml(request, objectid, changeform=True)

	def objectRowHtml(self, request, objectid, changeform=False):
		'''Return AJAX HTML which can be used to add items to the Django admin
			asynchronously using JavaScript. Uses the object template defined
			in the ModelAdmin property "objectrow_template" and the object field 
			name in "objectid_fieldname" property to retrieve the specific row
			of interest. Returns 404 if the object cannot be retrieved.			
		'''

		try: gobject = self.model.objects.get(**{self.objectid_fieldname : objectid})
		except self.model.DoesNotExist: return page_not_found(request)
		
		def list_display():
			'''Generator expression for the model admin list_display properties'''
			for mattr in getattr(self, 'list_display', []):
				if hasattr(gobject, mattr): yield getattr(gobject, mattr)
				elif hasattr(self, mattr):
					if callable(getattr(self, mattr)): yield getattr(self, mattr)(gobject)
					else: yield getattr(self, mattr)

		fcontext = {
			'admin_form' : self, 
			'object' : gobject, 
			'list_display' : list_display,
			'admin_change_url' : lambda: self.admin_change_url(gobject),
		}
		if changeform:

			def form_listheaders():
				'''Generator which returns model information for use as form headers'''
				if getattr(self, 'list_display'):
					for field_name in getattr(self, 'list_display', []):
						if hasattr(self, field_name):
							mfield = getattr(self, field_name, '')
							yield { 'name' : getattr(mfield, 'short_description', '') }
						elif self.model._meta.get_field_by_name(field_name):
							mfield = self.model._meta.get_field_by_name(field_name)[0]
							yield { 'name' : mfield.verbose_name, }

			fcontext.update({
				'objectrow_template_name' : self.objectrow_template,
				'changeform_list_display' : form_listheaders,
			})
		
		return render_to_response(self.object_changeform if changeform else self.objectrow_template, 
			fcontext, context_instance=RequestContext(request))

	def admin_change_url(self, object):
		return reverse(
			'admin:%s_%s_change' % self.app_model_labels,
			args=(getattr(object, 'pk'),))

	@property
	def app_label(self): return self.model._meta.app_label.lower()

	@property
	def model_label(self): return self.model._meta.object_name.lower()

	@property
	def app_model_labels(self): return self.app_label, self.model_label


class SearchModelAdmin(GuruModelAdmin):
	'''Provides a Django model admin which can be querried over a REST-like API.
		Designed to be consumed via the jQuery UI autocomplete plugin
	'''

	def searchUrls(self):
		''' Model search URLs (backend)
			@url search/json : POST a JSON encoded list of search parameters which
				can be used to search for model objects. Request example: 
				{"term" : "Example search term"}
				URL name: {{ appname }}-{{ modelname }}-lookup
		'''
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
			use with jQuery autocomplete by the objectData method
		'''
		response = {}
		if not lookupQuery: lookupQuery = self.objectLookupQuery
		if not objectData: objectData = self.objectData

		return object_lookup(request, lookupQuery, objectData)

	def get_urls(self):
		urls = super(SearchModelAdmin, self).get_urls()
		search_urls = self.searchUrls()
		return search_urls + urls


class RestModelAdmin(GuruModelAdmin):

	object_apicreate_permission = None
	object_apiupdate_permission = None
	rest_readonly_fields = ()

	def __init__(self, *args, **kwargs):
		super(RestModelAdmin, self).__init__(*args, **kwargs)
		if not self.object_apicreate_permission:
			self.object_apicreate_permission = '%s.add_%s' % self.app_model_labels
		if not self.object_apiupdate_permission:
			self.object_apiupdate_permission = '%s.change_%s' % self.app_model_labels
		# Set REST readonly fields to be the same as the admin readonly fields
		if not self.rest_readonly_fields and self.readonly_fields:
			self.rest_readonly_fields = self.readonly_fields

	def get_readonly_fields(self, request, obj=None, **kwargs):
		return modeladmin_readonly_fields(self, request)

	def restUrls(self):
		return patterns('',
			# url(r'^api/create/$',
			#	self.admin_site.admin_view(never_cache(self.createObject)),
			#	name='%s-%s-create' % self.app_model_labels),
			
			# Create new objects
			url(r'^api/create/$',
				api_request(self.object_apiupdate_permission)(GuruApiCreateView.as_view(
					model=self.model,
					model_objectid_fieldname=self.objectid_fieldname,
					get_modelform=self.get_form,)),
				name='%s-%s-apicreate' % self.app_model_labels),

			# Update existing objects
			url(r'^api/(?P<objectid>.+)/$',
				api_request(self.object_apicreate_permission)(GuruApiRestView.as_view(
					model=self.model,
					model_objectid_fieldname=self.objectid_fieldname,
					get_modelform=self.get_form,
					rest_readonly_fields=self.rest_readonly_fields)),
				name='%s-%s-apiupdate' % self.app_model_labels),

			# url(r'^(?P<objectid>.+)/api/$', 
			#	self.admin_site.admin_view(never_cache(self.updateObject)),
			#	name='%s-%s-update' % self.app_model_labels),
		)

	# def createNewObject(self):
	#	raise OperationError('Object create method undefined',
	#		error_code='Method-Undefined',
	#		user_message='The create method for this admin view has '
	#			+ 'not been defined. Override this method to provide a create method '
	#			+ 'for the model attached to this view. The method should provide '
	#			+ 'default values for required fields.',
	#			http_code=500)

	# def restApiMethod(self, api_method, response):
	# 	try: return api_method()
	#	except OperationError as err: return operation_error(err, response)
	#	except Exception as err: return operation_error(OperationError(err.message), response)

	# def createObject(self, request, response={}):
	#
	#	if request.method == 'POST':
	#
	#		def api_method():
				
	#			# Parse request body
	#			cdata = parse_request(request.body)
	#			if cdata.get('create'):

					# Create article page'
	# 				gobject = self.createNewObject()

	# 				# Add API points
	# 				response[self.objectid_fieldname] = getattr(gobject, self.objectid_fieldname)
	# 				response['href'] = reverse(
	# 						'admin:%s-%s-update' % self.app_model_labels,
	# 						args=(getattr(gobject, self.objectid_fieldname),))
	# 				# Add API instance Urls
	# 				if hasattr(self, 'instanceApiUrls'):
	# 					if callable(getattr(self, 'instanceApiUrls')):
	# 						response.update(self.instanceApiUrls(self, gobject))
	# 				response['operation'] = 'create-%s' % self.model._meta.object_name
	# 				return update_data(cdata, gobject, response=response)

	# 		return self.restApiMethod(api_method, response)

	# 	return bad_request(request)

	# def updateObject(self, request, objectid, response={}):

	# 	# Retrieve object reference
	# 	try: gobject = self.model.objects.get(**{ self.objectid_fieldname : objectid})
	# 	except self.model.DoesNotExist: return page_not_found(request)

	# 	if request.method == 'POST':

	# 		def api_method():
	# 			cdata = parse_request(request.body)
	# 			# Update properties
	# 			if cdata.get('update'):
	# 				return update_data(cdata, gobject, response=response)
	# 			# Remove from database
	# 			elif cdata.get('remove'):
	# 				gobject.delete()
	# 				response['operation'] = 'delete-%s' % self.model._meta.object_name
	# 				return operation_results(response, 'success')

	# 		return self.restApiMethod(api_method, response)

	# 	return bad_request(request)

	def get_urls(self):
		urls = super(RestModelAdmin, self).get_urls()
		rest_urls = self.restUrls()
		return rest_urls + urls