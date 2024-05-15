import logging, six

from django.views.generic.base import View
from django.forms.models import model_to_dict

from .. import apisettings as gapicodes
from ..errors import ConfigurationError, OperationError
from ..views import GuruApiRequestMixin
from ..forms.helpers import validate_form_data
from ..helpers import operation_results

from .forms import GuruFilterForm
from .helpers import django_querystring_filter_transform
from .errors import InvalidFilterFormOperation

logger = logging.getLogger(__name__)


class GuruQueryParamMixin(object):
	'''	Mixin class which provides methods for retrieving data from a querystring.
	'''
	def getQueryStringData(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the filter data from the request querystring parameters
		'''
		return dict(
			django_querystring_filter_transform(key, request.GET.getlist(key) if '[]' in key else request.GET.get(key))
				for key in six.iterkeys(request.GET)) if request else {}


class GuruQueryParamFilterFormMixin(GuruQueryParamMixin):
	'''	Mixin class which provides methods and properties for filtering view objects
		(using a filter form) via querystring parameters
	'''
	filterform = None

	def initFilterForm(self):
		if not self.filterform:
			raise ConfigurationError('No filter form class defined for the view')

	def getFilterFormParams(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve view or request parameters which should be added to the filter form
			initialization parameters.

			@returns dict
		'''
		fparams = {}
		if getattr(self.filterform, 'filtermodel', None) is None:
			fparams['filtermodel'] = self.model

		return fparams

	def getFilterData(self, request=None, vargs=None, vkwargs=None):
		return self.getQueryStringData(request=request, vargs=vargs, vkwargs=vkwargs)

	def getFilterForm(self, request=None, vargs=None, vkwargs=None):
		'''	Create the filter form instance which should be used for data validation
		'''
		fform = self.filterform(self.getFilterData(request=request, vargs=vargs, vkwargs=vkwargs), 
			**self.getFilterFormParams(request=request, vargs=vargs, vkwargs=vkwargs))

		return fform

	def getFilterParams(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve view or request parameters which should be added to the those provided by the
			filter form.

			@returns dict
		'''
		return {}

	def getQueryset(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the queryset for the model managed for the view
		'''
		# Create filter form
		if self.filterform:

			# Create filter form instance
			fform = self.getFilterForm(request, vargs=vargs, vkwargs=vkwargs)
			setattr(self, 'filterform_instance', fform)

			# Validate filter parameters
			if not fform.is_valid():
				logger.critical('Invalid filter form options. Errors:\n%s' % fform.errors.as_json())
				raise InvalidFilterFormOperation('Invalid request option', details=fform.errors.as_json())

			return fform.execute_filter(**self.getFilterParams(request=request, vargs=vargs, vkwargs=vkwargs))

		return super(GuruQueryParamFilterFormMixin, self).getQueryset(request=request, vargs=vargs, vkwargs=vkwargs)


class GuruFilterView(View, GuruApiRequestMixin):
	'''	Retrieve filter results which match a specific pattern

		@property filterform (default=guru.filter.forms.GuruFilterForm, required): 
			Filter form class which should be used for vaildating and submitting the filter query.

		@property filter_results_limit (int, default=None): Number of results to which the filter
			should be limited.

		@property response_message (default=None): Callback which can be used to attach messages to
			the view response. Signature:
				
			@input viewinstance (view instance): View instance to which the callback is attached
			@input success (bool): Whether the operation was successful. True if successful, False if not.
			@input request (WSGI request object): Request object
			@input vargs (view arguments, tuple): A tuple of the view arguments
			@input vkwargs (view keyword arguments, dictionary): A dictionary of the view keyword arguments
			@return dictionary: Dictionary of parameters to be added to the response. The callback response
				dictionary will be added directly to the response dictionary.
	'''
	filterform = GuruFilterForm
	filter_results_limit = None

	response_message = None

	def __init__(self, *args, **kwargs):
		super(GuruFilterView, self).__init__(*args, **kwargs)
		if not self.filterform:
			raise ConfigurationError('No filter form class defined for the view')

	def getFilterFormParams(self, request=None, vargs=None, vkwargs=None):
		'''	Retrieve view or request parameters which should be added to the filter form
			initialization parameters.

			@returns dict
		'''
		return {}

	def getFilterForm(self, request, filter_data, vargs=None, vkwargs=None):
		'''	Create the filter form instance which should be used for data validation
		'''
		return self.filterform(filter_data, self.getRequestFileData(request, vargs=vargs, vkwargs=vkwargs),
			**self.getFilterFormParams(request=request, vargs=vargs, vkwargs=vkwargs))

	def validateFilterData(self, request, filter_data, vargs=None, vkwargs=None):
		'''	Validate the filter data form a REST request
		'''
		# Create the form instance to be validated, validate filter data
		forminstance = self.getFilterForm(request, filter_data, vargs=vargs, vkwargs=vkwargs)
		validate_form_data(forminstance)
		return forminstance

	def getModelJsonData(self, instance, request, vargs=None, vkwargs=None):
		'''	Convert model instance data to JSON (dictionary).

			@input instance (model instance or None): Model instance for which the data should be converted.
			@input request (Django requst): Request object
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		return model_to_dict(instance) if instance else {}

	def filterResultJsonData(self, fresult, request=None, vargs=None, vkwargs=None):
		'''	(DEPRECATED) Transform the filter result to a dict which can be serialized by json.dumps
			Should use getModelJsonData preferentially.

			@input fresult (django.models.Model): Filter result to serialize
			@returns dict
		'''
		return self.getModelJsonData(fresult, request=request, vargs=vargs, vkwargs=vkwargs)

	def filterResults(self, filterforminstance, request=None, vargs=None, vkwargs=None):
		'''	Retrieve the filter results from the filte rform

			@input filterforminstance (filterform subclass): Validated filter form which should
				be used to retrieve the filter results
			@input request (request): Django request object
			@input vargs (tuple, default=None): List of arguments provided to the view processing method
				(get, put, post, delete).
			@input vkwargs (dict, default=None): List of keyword arguments provided to the view processing
				method (get, put, post, delete).
		'''
		return list(map(
			lambda filterresult: self.filterResultJsonData(filterresult, request, vargs=vargs, vkwargs=vkwargs),
			filterforminstance.execute_filter() if self.filter_results_limit is None \
				else filterforminstance.execute_filter()[:self.filter_results_limit]))

	def post(self, request, *args, **kwargs):
		'''	Proces a filter request
		'''
		response = {}

		# Parse request, retrieve parameters
		fdata = self.getRequestJsonData(request, args, kwargs)

		# Attempt to valdiate form data and retrieve filter results
		try: 

			# Validate filter request data
			forminstance = self.validateFilterData(request, fdata, vargs=args, vkwargs=kwargs)

			# Valid filters: execute and return results
			response.update({
					'results': self.filterResults(forminstance, request=request, vargs=args, vkwargs=kwargs),
				})

			# Add any response message associated with the view
			if callable(self.response_message):
				response.update(self.response_message(True, request, args, kwargs))
			
			# Return search results
			return operation_results(response)

		except OperationError as err:

			# Log and attach errors to response
			logger.debug(six.u('GuruFilterView: Request processing error. %s. Details: %s')
				% (str(err), str(getattr(err, 'details', ''))))
			response[gapicodes.API_ERRORS] = err.details
			
			# Add response message
			if callable(self.response_message):
				response.update(self.response_message(False, request, args, kwargs))

		return operation_results(response, gapicodes.API_FAIL, badrequest=True)
