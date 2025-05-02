''' Base Django views for the Guru and Acorn web frameworks. These view classes are part
	of a larger framework to help facilitate the creation of REST-like APIs efficiently.

	Within the Acorn framework, the view layer helps to orchestrate workflow. They accept
	requests, transform the incoming data (via form instances) into a format that can be 
	validated, persist the data back to database (also via form instances), and structure responses.
	Refer to https://code.oak-tree.tech/django-apps/guru/-/wikis/dev.data-models
	for additional detail.

	The view classes within this "base" module provide the core functionality of the framework
	and are primarily utilized for building interfaces which consume with the Django ORM. 
	There are two primary view classes:

	*	Management views: which manage "collections" of objects and provide methods to list,
		filter/search, and create new instances. A management view typicaly provides the root of
		related operations. Example: `/object/`
	* 	REST views: which support operations for an individual model and provide the ability to
		retrieve details, update attributes, and remove an object instance. It is typically
		part of a resource tree and includes an object ID parameter in the URL. Example:
		`/object/{ object-id }`.

	View instances can be customized through their workflows and "lifecycle hooks." Refer to
	https://code.oak-tree.tech/django-apps/guru/-/wikis/dev.view-workflow for additional detail.
'''
import json, traceback, logging, six, django
from collections import namedtuple

from django.http import HttpResponse, HttpResponseBadRequest
from django.template import Context, RequestContext, loader, Template, TemplateDoesNotExist

from django.core.paginator import Paginator

from django.views.generic.base import View
from django.views.defaults import permission_denied, page_not_found, server_error

from django.forms.models import model_to_dict

from ..auth import secure_signature_cleanup

from ..helpers import each, assignkey, parse_request, operation_results, GuruLabsJsonEncoder
from ..helpers.compatability import guru_page_not_found
from ..errors import OperationError, AuthError, ConfigurationError, ConnectionError, ParseError, GuruFormError, \
	ApiPaginationError, operation_error
from ..forms.helpers import validate_form_data

from .. import apisettings as gapicodes
from ..helpers.utils import apisettings as gutilsapi
from ..helpers.utils import apisettings as gcapicodes

logger = logging.getLogger(__name__)


# View helper structures: pagination

RequestPaginationComponents = namedtuple('RequestPaginationComponents', ('page', 'items'))
PaginationData = namedtuple('PaginationData', ('data', 'pagemanager', 'page'))


PAGINATION_COMPONENTS = gutilsapi.PAGINATION_COMPONENTS
PAGINATION_PARAMETERS = gutilsapi.PAGINATION_PARAMETERS


# View helper methods: pagination

def request_pagination_components(request, 
		pagination_page_query_parameter_name=gcapicodes.API_PAGINATION_PAGE, 
		pagination_page_default=gcapicodes.API_PAGINATION_PAGE_DEFAULT,
		pagination_items_query_parameter_name=gcapicodes.API_PAGINATION_ITEMS, 
		pagination_items_default=gcapicodes.API_PAGINATION_ITEMS_DEFAULT):
	'''	Retrieve the pagination components (page, items) from the request querystring parameters

		@input pagination_page_query_parameter_name (str): Name of the query string parameter from which
			pagination should be taken.
		@input pagination_page_default (int or str): Page number to be used by default if the
			the querystring does not specify the page.
		@input pagination_items_query_parameter_name (str): Name of the query string parameter from
			which the number of desired items should be taken for the request.
		@input pagination_items_default (int or str): Default number of items to be used if the 
			querystring does not specify the number of items.

		@returns RequestPaginationComponents: page (int), items (int)
	'''
	# Retrieve page and items parameters from the request
	page = int(request.GET.get(pagination_page_query_parameter_name, pagination_page_default))
	items = int(request.GET.get(pagination_items_query_parameter_name, pagination_items_default))

	return RequestPaginationComponents(page, items)


def pagination_data(pagedata, page_number=None, page_num_results=None, page_first=None,
		page_last=None, result_total=None, result_range_start=None, result_range_stop=None,
		next_page_number=None, previous_page_number=None):
	'''	Encode pagination data structure. Inputs without a pagination parameter will be omitted.

		@input pagedata (dict): Dictionary of data to which the pagination parameters should be added
		@input page_number (int, default=None): Current page
		@input page_num_results (int, default=None)
	'''
	if not isinstance(pagedata, dict):
		raise ConfigurationError('pagedata must be a dictionary instance')

	if page_number: pagedata[gutilsapi.API_PAGINATION_PAGE] = page_number
	if page_num_results: pagedata[gutilsapi.API_PAGINATION_PAGE_NUM_RESULTS] = page_num_results
	if page_first: pagedata[gutilsapi.API_PAGINATION_PAGE_FIRST] = page_first
	if page_last: pagedata[gutilsapi.API_PAGINATION_PAGE_LAST] = page_last
	if result_total: pagedata[gutilsapi.API_PAGINATION_RESULT_TOTAL] = result_total
	if result_range_start: pagedata[gutilsapi.API_PAGINATION_RESULT_RANGE_START] = result_range_start
	if result_range_stop: pagedata[gutilsapi.API_PAGINATION_RESULT_RANGE_STOP] = result_range_stop
	if next_page_number: pagedata[gutilsapi.API_PAGINATION_PAGE_NEXT] = next_page_number
	if previous_page_number: pagedata[gutilsapi.API_PAGINATION_PAGE_PREVIOUS] = previous_page_number

	return pagedata


def queryset_pagination_data(page, pagemanager):
	'''	Create a dictionary with the pagination data associated with the 
		provided page and pagemanager.

		@input page (django.core.paginator.Page)
		@input pagemanager (django.core.paginator.Paginator)

		@returns dict
	'''
	return pagination_data({}, page_number=page.number, page_num_results=pagemanager.per_page,
		page_first=1, page_last=pagemanager.num_pages, result_total=pagemanager.count, 
		result_range_start=page.start_index(), result_range_stop=page.end_index(), 
		next_page_number=page.next_page_number() if page.has_next() else None,
		previous_page_number=page.previous_page_number() if page.has_previous() else None)


def paginated_api_data(jsontransform, queryset, pagenum=1, items=100):
	'''	Create a paginated set of results that can be encoded as a JSON string

		@returns tuple(data, pagemanager, page)
	'''
	if not callable(jsontransform):
		raise ApiPaginationError('jsontransform not a callable function', 
			error_code=gutilsapi.API_PAGINATION_ERROR_TRANSFORM_FUNCTION)

	# Create paginator object for managing the loading of items
	pagemanager = Paginator(queryset, items)

	# Determine if data needs to be paginated, if not return results
	if not pagemanager.num_pages > 1 and pagenum == 1:
		return PaginationData(list(map(jsontransform, queryset)), pagemanager, None)

	# Verify that the requested page falls within the range of results
	if not pagenum in pagemanager.page_range:
		emsg = 'Requested page, %r, outside of results: %r-%r' % (pagenum, 1, pagemanager.num_pages)
		raise ApiPaginationError(emsg, user_message=emsg, error_code=gutilsapi.API_PAGINATION_ERROR_OUT_OF_BOUNDS)

	# Generate page and response for requested page
	page = pagemanager.page(pagenum)
	return PaginationData(list(map(jsontransform, page.object_list)), pagemanager, page)


def paginated_api_results(jsontransform, queryset, pagenum=1, items=100, 
		response_content_type='%s; charset=utf-8' % gapicodes.HTTP_CONTENT_TYPE_JSON):
	''' Returns an HTTP response which includes paginated data (attached as JSON encoded header value)
		
		@input jsontransform (callable): function which serializes individual model entries to JSON.
			jsontransform should take an individual model entry and return a dictionary structure
			which can be serialized using the GuruLabsJsonEncoder.
		@input queryset (queryset): Set of model results to be included in JSON output.
		@input pagenum (int, default=1): Result page
		@input items (int, default=100): Number of items to include on each page
	'''
	pdata = paginated_api_data(jsontransform, queryset, pagenum=pagenum, items=items)

	# Determine if data needs to be paginated, if not return results without headers
	if not pdata.pagemanager.num_pages > 1 and pagenum == 1:
		return HttpResponse(json.dumps(pdata.data, cls=GuruLabsJsonEncoder), content_type=response_content_type)

	# Generate page and response for requested page
	response = HttpResponse(json.dumps(pdata.data, cls=GuruLabsJsonEncoder), content_type=response_content_type)

	# Attach pagination data as JSON encoded header string
	response[gutilsapi.API_PAGINATION_HEADER] = json.dumps(queryset_pagination_data(pdata.page, pdata.pagemanager))

	return response


# Generic Views

def bad_request(request, template_name='400.html'):
	'''400 error handler'''

	try: template = loader.get_template(template_name)
	except TemplateDoesNotExist:
		template = Template('<h1>Bad Request (400)</h1>')
	return HttpResponseBadRequest(template.render(Context({})))


# Search Views

def object_lookup(request, lookupQuery=None, objectData=None, response=None, **kwargs):

	if not response: response = {}
	
	if request.method != 'POST': return bad_request(request)
	# Parse search request
	d = parse_request(request.body)
	# Search database
	results = lookupQuery(d, **kwargs)
	# Return search data
	response['results'] = list(map(objectData, results))
	return HttpResponse(json.dumps(response), cls=GuruLabsJsonEncoder)


# REST Views - Guru API


class GuruApiRequestMixin(object):
	'''	Mixin used to add properties for retrieving object JSON and file data from Django requests
	'''
	def getRequestJsonData(self, request, vargs=None, vkwargs=None):
		''' Retrieve JSON API data from an HTTP request body
			
			@input request (WSGI request instance): Request instance from which the data should be retrieved
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		odata = parse_request(request.body)
		if isinstance(odata, dict):
			secure_signature_cleanup(odata, allkeys=True)
		return odata

	def getRequestFileData(self, request, vargs=None, vkwargs=None):
		'''	Retrieve the FILES object from an HTTP request
			
			@input request (WSGI request instance): Request instance from which the data should be retrieved
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).

			@returns dict
		'''
		return request.FILES


class GuruApiObjectMixin(object):
	'''	Mixin used to add propertis and methods for serializing Django models to a format compatible with the
		Guru Labs API.

		@property model: Model class associated with the view

		@model_objectid_fieldname (str, default='pk'): Field name which should be used to
			when retrieving a model instance. The field name should be able to resolve
			instances of the model uniquely. Used by getObject.
		@model_objectid_fieldname (str, default='id'): Field name which should be used
			when serializing objects to JSON.
	'''
	model = None
	model_objectid_fieldname = 'pk'
	response_objectid_fieldname = 'id'

	def getModelPrimaryKeyField(self, instance=None, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the primary key field for the instance or model class associated with the view
		'''
		if not instance and not self.model:
			raise ConfigurationError('Unable to initialize %s, invalid model reference' % type(self).__name__)

		# Retrieve the meta class associated with the model
		if instance:
			meta,modelclass = instance._meta, type(instance)
		else: meta,modelclass = self.model._meta, self.model

		# If the model is part of an inheritance chain, iterate across the fields in the combined
		# model instance to locate the first (root) primary key field. The fields should be ordered 
		# by the inheritance tree with the most distance ancestor's fields first.
		if meta.parents:
			for f in meta.get_fields():
				if f.primary_key:
					return f

		# Default case: retrieve the primary key via the `pk` attribute of the class.
		else: return meta.pk

		raise ValueError(
			'Unable to retrieve primary key field for the provided model %s' % modelclass.__name__)
	
	def getModelJsonData(self, instance, request, vargs=None, vkwargs=None):
		'''	Convert model instance data to JSON (dictionary)

			@input instance (model instance or None): Model instance for which the data should be converted.
			@input request (Django requst): Request object
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		return model_to_dict(instance) if instance else {}


class GuruApiGroupPaginationMixin(object):
	'''	Mixion used to add properties and methods for retrieving paginated API results
	'''
	pagination_page_query_parameter_name = gutilsapi.API_PAGINATION_PAGE
	pagination_page_default = gutilsapi.API_PAGINATION_PAGE_DEFAULT
	pagination_items_query_parameter_name = gutilsapi.API_PAGINATION_ITEMS
	pagination_items_default = gutilsapi.API_PAGINATION_ITEMS_DEFAULT


class GuruApiGroupObjectMixin(GuruApiGroupPaginationMixin):
	'''	Mixin used to add properties and methods for retrieving groups of Django models and serializing the results
		to a format compatible with the Guru Labs API. The mixin is intended to be used with GuruApiCoreView
		subclasses and requires that a getObjectManager and getModelJsonData be implemented on the view class to which
		it is added.

		GET: Retrieve a paginated list of existing model instances
	'''

	def initGroupObjectFeatures(self):
		'''	Ensure that required components for the mixin are available and initialize properties
		'''
		if not callable(getattr(self, 'getObjectManager', None)):
			raise ConfigurationError('Unable to initialize API group object features, no '
				+ 'getObjectManager method available. This must be implemented on the view class.')
		if not callable(getattr(self, 'getModelJsonData', None)):
			raise ConfigurationError('Unable to initialize API group object features, no '
				+ 'getModelJsonData method available. This must be implemented on the view class.')

	def getQueryset(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the queryset for the model managed for the view
		'''
		return self.getObjectManager(request=request, vargs=vargs, vkwargs=vkwargs).all()

	def getModelJsonData(self, instance, request, vargs=None, vkwargs=None):
		'''	Convert model instance data to JSON (dictionary)

			@input instance (model instance or None): Model instance for which the data should be converted.
			@input request (Django requst): Request object
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		data = super(GuruApiGroupObjectMixin, self).getModelJsonData(instance, request, vargs=vargs, vkwargs=vkwargs)
		if instance and request.method == 'GET':
			data[self.getModelPrimaryKeyField(instance=instance).name] = instance.pk

		return data

	def get(self, request, *args, **kwargs):
		'''	Provide paginated results of existing model instances
		'''
		# Retrieve page and items parameters from the request
		page, items = request_pagination_components(request, 
			self.pagination_page_query_parameter_name, self.pagination_page_default,
			self.pagination_items_query_parameter_name, self.pagination_items_default)
		
		return paginated_api_results(lambda gobject: self.getModelJsonData(gobject, request, vargs=args, vkwargs=kwargs), 
			self.getQueryset(request=request, vargs=args, vkwargs=kwargs), page, items)


class GuruApiCoreViewMixin(GuruApiObjectMixin):
	'''	Mixin class that inherits from GuruApiObjectMixin that provides additional methods
		for retrieving object instances from a Django model.
	'''
	def initCoreViewFeatures(self):
		'''	Ensure that a model is present and add DoesNotExist to the model as a property
		'''
		if not self.model:
			raise ValueError('Unable to initialize %s: invalid model class %r' 
				% (str(type(self)), self.model))

		self.DoesNotExist = self.getDoesNotExist()

	def getDoesNotExist(self):
		'''	Retrieve the DoesNotExist error that should be used for the view
		'''
		return self.model.DoesNotExist

	def getObjectManager(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the object manager for the model managed by the view
			@input request (Django request, default=None): View request
			@returns Django model object manager
		'''
		return self.model.objects

	def getObject(self, objectid, request=None, vargs=None, vkwargs=None):
		'''	Retrieve a specific instance of the model
			@input objectid (str): Object ID/primary key
			@input request (Django request, default=None): View request
			@returns Django model instance
		'''
		return self.getObjectManager(request, vargs, vkwargs).get(**{ self.model_objectid_fieldname : objectid })


class GuruApiCoreView(View, GuruApiCoreViewMixin, GuruApiRequestMixin):
	'''	Core class used for RLabs API views. Provides convenience methods for retrieving
		objects and serializing data in a uniform fashion. The core class is the ancestor
		for all Guru Labs API views.

		For views which will validate data using Guru model forms use the GuruApiBaseView
		as a parent class.
	'''
	def __init__(self, *args, **kwargs):
		super(GuruApiCoreView, self).__init__(*args, **kwargs)
		self.initCoreViewFeatures()


class GuruApiBaseView(GuruApiCoreView):
	'''	Base class used for RLabs API views. The Guru Labs API loosely follows REST
		where GET requests can be used to retrieve a JSON encoded version of a model,
		PUT requests can be used to update an existing model instance, POST requests
		can be used to create new instances, and DELETE requests can be used to remove
		model instances. (Inherits from GuruApiCoreView.)

		In general, one view is used for creating an instance, and a second view is used
		for modifying/updating, retrieving details, and removing it.

		This class provides convenience methods and properties that are common to all 
		views and make it easier to retrieve model instances and validate form data.

		@modelform (ModelForm class): Django ModelForm class which should be used
			for validating form data, prior to creating or modifying a model instance.
			Works alongside get_modelform. Used by getObjectForm. If both modelform
			and get_modelform are present, getObjectForm will make use of modelform
			preferentially.
		@get_modelform (function which returns a modelform class, intended to be used
			with the Django admin system): A function which returns a ModcelForm class.
			The get_modelform function is intended to be used with the Django admin
			system. Used by getObjectForm and works alongside the modelform property.
			If both modelform and get_modelform are present, getObjectForm will make 
			use of modelform preferentially.

		@rest_readonly_fields (tuple, default=empty tuple): A tuple of fields which
			may not be updated via REST requests (POST or PUT), though may be updated
			by Django admin full form requests.

		@property response_message (default=None): Callback which can be used to attach messages to
			the view response. Signature:
				
				@input viewinstance (view instance): View instance to which the callback is attached
				@input gobject (object instance): Object instance created by the view
				@input success (bool): Whether the operation was successful. True if successful, False if not.
				@input request (WSGI request object): Request object
				@input vargs (view arguments, tuple): A tuple of the view arguments
				@input vkwargs (view keyword arguments, dictionary): A dictionary of the view keyword arguments
				
				@return dictionary: Dictionary of parameters to be added to the response. The callback response
					dictionary will be added directly to the response dictionary.

		@property response_data (default=None): Callback which can be used to attach data or properties to the
			view response. (The data is placed at the root of the response.) Signature:

				@input viewinstance (view instance): View instance to which the callback is attached
				@input gobject (object instance): Object instance created by the view
				@input success (bool): Whether the request was successful or not
				@input request (WSGI request object): Request object
				@input vargs (view arguments, tuple): A tuple of the view arguments
				@input vkwargs (view keyword arguments, dictionary): A dictionary of the view keyword arguments
				
				@return dictionary: Dictionary of parameters to be added to the response.

			response_data is invoked for both successful and unsuccessful requests and is the last set
			of parameters added to the response.

		@property response_object_data (default=None): Callback which can be used to attach object data to
			the view response. (The data will be placed in the 'object-data' section of the response.) 
			The callback is only invoked if the request is successful. Signature:

				@input viewinstance (view instance): View instance to which the callback is attached
				@input gobject (object instance): Object instance created by the view
				
				@return dictionary: Dictionary of parameters to be added to the response. The callback response
					dictionary will be added to an 'object-data' key of the dictionary.
	'''

	response_message = None
	response_object_data = None
	response_data = None

	def get_response_objectid(self, gobject):
		return getattr(gobject, self.response_objectid_fieldname, None)

	modelform = None
	get_modelform = None

	rest_readonly_fields = tuple()

	def getFormClass(self, request, vargs=None, vkwargs=None):
		'''	Retrieve the form class for the view

			@input request: WSGI request instance
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		# Add REST API flag to request META
		request.rest_api = True # Used to retrieve rest_readonly_fields

		# Retrieve model form
		formclass = self.modelform
		if not formclass:
			if not callable(self.get_modelform):
				raise OperationError(
					'No modelform class provided or get_modelform method specified', 
					http_code=500)
			formclass = self.get_modelform(request)

		return formclass

	def prepareModelData(self, instance, request_data, request=None, vargs=None, vkwargs=None):
		'''	Convert model instance data and request data to a form which can be validated by a view form

			@input instance (model instance or None): Model instance for which the data should be prepared.
			@input request_data (dict): Dictionary of values which are to be updated on the model instance
			@input request (Django request, default=None): Request associated with the mdoel isntance and request data
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
			
			@returns dict
		'''
		# Convert model data to dictionary
		odata = self.getModelJsonData(instance, request, vargs, vkwargs)
		
		# Add request data to object data
		odata.update(request_data)
		return odata

	def getObjectForm(self, request, request_data, instance=None, vargs=None, vkwargs=None):
		''' Retrieve the form instance which should be used for data validation.
			A full set of the object model data and files associated with the request 
			are added to the form instance as part of initialization.

			@input request : WSGI request instance
			@input request_data : Dictionary or dictionary like object that should be 
				used to instantiate the form instance
			@input instance (default=None): A model instance that should be added to
				the form instance
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
			
			@returns instantiated form object
		'''
		# Return an instantiated form class to verify the data
		return self.getFormClass(request, vargs=vargs, vkwargs=vkwargs)(
			self.prepareModelData(instance, request_data, request, vargs, vkwargs),		# Model data to be validated
			self.getRequestFileData(request, vargs=vargs, vkwargs=vkwargs),				# Files associated with model
			instance=instance, 															# Model instance
			**self.getFormKeywordArguments(request, vargs=vargs, vkwargs=vkwargs))		# Additional keyword arguments

	def getFormKeywordArguments(self, request, vargs=None, vkwargs=None):
		'''	Retrieve optional keyword arugments for the form

			@returns dict or OrderedDict
		'''
		return {}

	def validateData(self, request, object_data, objectid=None, vargs=None, vkwargs=None):
		''' Validate the data from a REST request

			@input request : WSGI request instance
			@input object_data : Request data to be validated
			@input objectid (default=None) : ID of the object which should be retrieved.
				If no ID is provided, a new instance of the object will be created
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).

			@returns tuple
				gobject : Object instance
				status (str): Status code describing the result of the operation
				opdetails (dict): Details about the operation 

		'''
		# Retrieve object from database
		if objectid: gobject = self.getObject(objectid, request, vargs=vargs, vkwargs=vkwargs)
		else: gobject = None
		
		# Create form instance to be validated
		forminstance = self.getObjectForm(request, object_data, instance=gobject, vargs=vargs, vkwargs=vkwargs)
		
		# Validate data, save form model/object instance
		if validate_form_data(forminstance):
			gobject = self.saveObjectData(request, forminstance, vargs, vkwargs)
			opdetails = getattr(forminstance, 'opdetails', {})
			return gobject, gapicodes.API_SUCCESS, opdetails

	def saveObjectData(self, request, forminstance, vargs=None, vkwargs=None):
		'''	Save object data (via form instance) and perform any additional processing
			
			@input request (WSGI request object)
			@input forminstance (Django form): Django form instance to be saved
			@input vargs (tuple): Tuple of the view arguments
			@input vkwargs (kwargs): Tuple of the view keyword arguments
			
			@returns model instance
		'''
		return forminstance.save()


class GuruApiCreateView(GuruApiBaseView):
	''' Provide API access points to create new model instances. When
		interacting with view endpoints, data should be JSON encoded.
		Data should be validated using a valid django.ModelForm instance.

		POST : Create a new model instance.
	'''
	property_url_apiupdate = 'url_apiupdate'
	property_url_admin_apiupdate = 'url_admin_apiupdate'

	def operationCode(self, request, request_data=None, vargs=None, vkwargs=None):
		'''	Return the operation code for the view and the request
		'''
		if request.method == 'POST':
			return gapicodes.API_OBJECT_CREATE
		
		raise OperationError('Unsupported request method: %r' % request.method)

	def get(self, request, *args, **kwargs): return self.http_method_not_allowed(request)
	def put(self, request, *args, **kwargs): return self.http_method_not_allowed(request)

	def post(self, request, *args, **kwargs):
		'''	Process a POST request
			@input request (WSGI request instance)
		'''

		response = {}

		# Parse request, retrieve parameters
		odata = self.getRequestJsonData(request, args, kwargs)

		try:
			# Validate request data
			gobject, opresult, opdetails = self.validateData(request, odata, vargs=args, vkwargs=kwargs)
			
			# Update client with object UID
			gobject_id = self.get_response_objectid(gobject)
			if gobject_id:
				response[gapicodes.API_OBJECT_DATA] = {
					# Add database ID to response
					self.response_objectid_fieldname : gobject_id,
				}
			
			# Add client ID to response (helps with client-side filtering)
			if odata.get(gapicodes.API_CLIENT_ID):
				response[gapicodes.API_CLIENT_ID] = odata.get(gapicodes.API_CLIENT_ID)
			
			# Add object data properties to response
			if callable(self.response_object_data):

				# Update object data with additional details (creae object data structure if it doesn't exist)
				object_data = response.get(gapicodes.API_OBJECT_DATA, {})
				object_data.update(self.response_object_data(gobject))
				response[gapicodes.API_OBJECT_DATA] = object_data
			
			# Add message components to response
			if callable(self.response_message):
				response.update(self.response_message(gobject, True, request, args, kwargs))
			
			# Additional details from operation
			if opdetails: response.update(opdetails)
			
			# Add update URL
			updateurl = getattr(gobject, self.property_url_apiupdate , None) \
				or getattr(gobject, self.property_url_admin_apiupdate, None)
			if updateurl: response[gapicodes.API_UPDATE_URL] = updateurl

			# Add other data properties to the response
			if callable(self.response_data):
				response.update(self.response_data(gobject, True, request, args, kwargs))
				
			return operation_results(response, opresult, 
				operation=self.operationCode(request, odata, vargs=args, vkwargs=kwargs))

		# Unable to validate data
		except GuruFormError as err:

			# Log error
			logger.debug(six.u('GuruApiCreateView: Request processing error. %s. Details: %s')
				% (str(err), str(getattr(err, 'details', ''))))
			response[gapicodes.API_ERRORS] = err.details
			
			# Add error message
			if callable(self.response_message):
				response.update(self.response_message(None, False, request, args, kwargs))
			
			# Add other data properties to the error
			if callable(self.response_data):
				response.update(self.response_data(None, False, request, args, kwargs))

		return operation_results(response, gapicodes.API_FAIL, badrequest=True)


class GuruApiObjectManagementView(GuruApiGroupObjectMixin, GuruApiCreateView):
	'''	API view class which can be used to list existing instances and create new instances 
		of model data (inherits from GuruApiCreateView).

		POST: Create a new instance of a model
		GET: Retrieve a paginated list of existing model instances
	'''
	def __init__(self, *args, **kwargs):
		'''	Initialize the group API object management view
		'''
		super(GuruApiObjectManagementView, self).__init__(*args, **kwargs)
		self.initGroupObjectFeatures()

	def getModelSchema(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the JSON representation of the model schema (processed 
			as part of options requests).
		'''
		schema_omit = getattr(self.model, 'schema_fields_omit', set())

		return {
			'api': self.model._meta.app_label,
			'model': self.model._meta.verbose_name,
			'pk': self.getModelPrimaryKeyField(request=request, vargs=vargs, vkwargs=vkwargs).name,
			'fields': [f.name for f in self.model._meta.fields if not f.name in schema_omit],
			'schema': {
				f.name: {
					'verbose_name': f.verbose_name,
					'help_text': f.help_text,
					'blank': f.blank,
					'null': f.null,
					'editable': f.editable,
				} for f in self.model._meta.fields if not f.name in schema_omit
			},
		}

	def schema_data(self, schema, request=None, vargs=None, vkwargs=None):
		''' Method called during options requests which allow the injection of additional
			parameters into the model schema. (Model should modify the schema in place and
			return the modified schema version.)

			@input schema (dict): Schema generated by the model instance
			@input request (WSGI request instance, default=None): Options request instance
			@input vargs (tuple, default=None): Arguments passed to the view.
			@input vkwargs (dict, default=None): Keyword arguments passed to the view.
			
			@returns modified version of the schema
		'''
		return schema

	def options(self, request, *args, **kwargs):
		'''	Provide schema information about the view model
		'''
		response = {}

		try:

			# Create schema from model definition
			schema = self.getModelSchema(request=request, vargs=args, vkwargs=kwargs)
			self.schema_data(schema, request=request, vargs=args, vkwargs=kwargs)
			response.update(schema)
			success = True

		except Exception as err:
			logger.error('Unable to serialize model options. Error:\n%s' % err)
			success = False

		return operation_results(response, operation=gapicodes.API_OBJECT_SCHEMA, badrequest=not success)


class GuruApiListView(View, GuruApiGroupObjectMixin, GuruApiCoreViewMixin):
	'''	API view class which can be used to list existing instances of model data.

		GET: Retrieve a paginated list of existing model instances
	'''
	def __init__(self, *args, **kwargs):
		'''	Initilaize the group API list view
		'''
		super(GuruApiListView, self).__init__(*args, **kwargs)
		self.initGroupObjectFeatures()


class GuruApiDetailsMixin(object):
	'''	Mixin object that provides a GET method for retrieving individual object instances.
	'''

	def get(self, request, objectid, *args, **kwargs):
		''' Retrieve a model instance encoded as JSON
		'''
		try: gobject = self.getObject(objectid, request, vargs=args, vkwargs=kwargs)
		except self.DoesNotExist as err:
			return guru_page_not_found(request, err)

		return HttpResponse(json.dumps(self.getModelJsonData(gobject, request, vargs=args, vkwargs=kwargs),
			cls=GuruLabsJsonEncoder))


class GuruApiDetailsView(View, GuruApiDetailsMixin, GuruApiCoreViewMixin):
	'''	API view which can be used to retrieve the details of an existing model instance.

		GET: Retrieve details for an existing model instance
	'''
	def __init__(self, *args, **kwargs):
		super(GuruApiDetailsView, self).__init__(*args, **kwargs)
		self.initCoreViewFeatures()



class GuruApiObjectUpdateMixin(object):
	'''	Mixin object which provides PUT, PATCH, and DELETE methods for updating object properties.

		PUT/PATCH : Update model data
		DELETE : Remove the object from the database

		@cache_object_argument_name (str, default='gobject'): Most methods within the 
			the GuruApiRestView provide the view keyword arguments as an input.
			This provides a mechanism that can be used to cache values from one method
			for use in another. The view put, post, and delete methods will first
			attempt to retrieve the object associated with the view from the keyword arguments
			using the argument name specified by this property before attempting to retrieve
			the object from the database. This provides a mechanism for child classes
			to cache values and avoid fetching data from the database unnecessarily.
	'''
	cache_object_argument_name = 'gobject'

	def operationCode(self, request, request_data=None, vargs=None, vkwargs=None):
		'''	Return the operation code for the view and the request
		'''
		if request.method.upper() in ('PUT', 'PATCH'):
			return gapicodes.API_OBJECT_UPDATE
		elif request.method.upper() == 'DELETE':
			return gapicodes.API_OBJECT_DELETE

		raise OperationError('Unsupported request method: %r' % request.method)

	def getObject(self, objectid, request=None, vargs=None, vkwargs=None):
		'''	Retrieve a specific instance of the model. Looks first in the vkwargs to see if 
			an object has been cached using self.cache_object_argument_name as a key.
			If an object reference is available, that value is returned rather than retrieving
			the model from the database.

			@input objectid (str): Object ID/primary key
			@input request (Django request, default=None): View request
			@returns Django model instance
		'''
		# Attempt to retrieve cached value from vkwargs
		if vkwargs and vkwargs.get(self.cache_object_argument_name):
			return vkwargs.get(self.cache_object_argument_name)

		# Retrieve object from the database
		return super().getObject(objectid, request=request, vargs=vargs, vkwargs=vkwargs)

	def deleteObject(self, instance, request=None, vargs=None, vkwargs=None):
		''' Remove the object instance.

			@input instance (models.Model): Model instance to be removed
			@input request (Django request, default=None): View request
		'''
		instance.delete()

	def put(self, request, objectid, *args, **kwargs):
		''' Update model instance attribute. Model data should be sent as JSON
			encoded key-value pairs.
		'''
		response = {}

		# Parse request, retrieve parameters
		udata = self.getRequestJsonData(request, args, kwargs)

		# Prevent overwriting a readonly field
		invalid_keylist = set(udata.keys()).intersection(
			set(self.rest_readonly_fields))
		if len(invalid_keylist) > 0:
			errorstring_keylist = ', '.join((str(key) for key in invalid_keylist))
			raise OperationError('Unable to update file keys: %s' 
				% errorstring_keylist, http_code=400)

		try:
			gobject, opresult, opdetails = self.validateData(request, udata, objectid, vargs=args, vkwargs=kwargs)
			if opdetails: response.update(opdetails)

			# Add object data properties to response
			if callable(self.response_object_data):
				response[gapicodes.API_OBJECT_DATA] = self.response_object_data(gobject)

			# Add message components to response
			if callable(self.response_message):
				response.update(self.response_message(gobject, True, request, args, kwargs))

			# Add other data properties to the response
			if callable(self.response_data):
				response.update(self.response_data(gobject, True, request, args, kwargs))

			return operation_results(response, opresult, self.operationCode(request, udata, vargs=args, vkwargs=kwargs))
		
		# Unable to retrieve object
		except self.DoesNotExist as err:
			return guru_page_not_found(request, err)
		
		# Unable to validate form
		except GuruFormError as err:
			
			# Log error
			logger.debug(six.u('GuruApiCreateView: Request processing error. %s. Details: %s')
				% (str(err), str(getattr(err, 'details', ''))))
			response[gapicodes.API_ERRORS] = err.details
			
			# Add error message
			if callable(self.response_message):
				response.update(self.response_message(None, False, request, args, kwargs))
			
			# Add other data properties to the error
			if callable(self.response_data):
				response.update(self.response_data(None, False, request, args, kwargs))

		return operation_results(response, gapicodes.API_FAIL, badrequest=True)

	def patch(self, request, objectid, *args, **kwargs):
		'''	Update an existing model definition
		'''
		return self.put(request, objectid, *args, **kwargs)

	def delete(self, request, objectid, *args, **kwargs):

		# Retrieve object
		try: gobject = self.getObject(objectid, request, vargs=args, vkwargs=kwargs)
		except self.DoesNotExist as err:
			return guru_page_not_found(request, err)

		# Remove object
		self.deleteObject(gobject, request=request, vargs=args, vkwargs=kwargs)
		return operation_results({}, gapicodes.API_SUCCESS, self.operationCode(request, vargs=args, vkwargs=kwargs))


class GuruApiRestView(GuruApiObjectUpdateMixin, GuruApiDetailsMixin, GuruApiBaseView):
	'''Provide API access points to retrieve JSON encoded model data,
		update/modify, or delete a model instance

		POST : Returns a 400 error, creating models should be done with
			a dedicated view at a create URL
		PUT : Update model data
		GET : Retrieve a JSON encoded version of the model data
		DELETE : Remove the object from the database

		@cache_object_argument_name (str, default='gobject'): Most methods within the 
			the GuruApiRestView provide the view keyword arguments as an input.
			This provides a mechanism that can be used to cache values from one method
			for use in another. The view put, post, and delete methods will first
			attempt to retrieve the object associated with the view from the keyword arguments
			using the argument name specified by this property before attempting to retrieve
			the object from the database. This provides a mechanism for child classes
			to cache values and avoid fetching data from the database unnecessarily.
	'''
	def post(self, request, objectid, *args, **kwargs): return self.http_method_not_allowed(request)

	
		