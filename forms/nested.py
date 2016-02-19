# Guru Labs Nested Forms: Utilities which allow for form instances to be nested inside one another.
# (For nested model forms see the classes in guru.forms.related.)
import json, logging

from django import forms
from ..helpers import omit, gextend
from ..errors import ConfigurationError
from .. import apisettings as gapicodes

from .base import GuruValidationError

logger = logging.getLogger(__name__)


# Nested data validation helpers

def validate_nested_formdata(forminstance, data_clientid_fieldname=gapicodes.API_CLIENT_ID):
	''' Validate instances of related models
		
		@input forminstance (Form instance): Form instance to be validated
		@Input data_clientid_fieldname (str, default=gapicodes.API_CLIENT_ID):
			Field name to which the client ID is attached. (Included in error responses.)

		@returns None (if no errors) or dictionary of errors indexed to field name
	'''
	# Validate the form data
	if forminstance.is_valid(): return None
	
	# Compile error list
	errorlist =  { gapicodes.API_ERRORS : json.loads(forminstance.errors.as_json()) }
	if getattr(forminstance, data_clientid_fieldname, None):
		# Update error list with object client ID
		errorlist.update({ data_clientid_fieldname : 
			getattr(forminstance, data_clientid_fieldname, None) })
	
	return errorlist


class NestedFormField(forms.Field):
	'''	Form field which can be used as a base for nested form fields. Provides methods for creating
		form instances from field data and for validating the data.

		@property formclass (forms.Form): Form class to be used for valiting nested field data
	'''

	formclass = None

	default_error_messages = gextend(forms.Field.default_error_messages or {}, {
			'invalid_form_data': 'Unable to validate the form data'
		})

	def __init__(self, *args, **kwargs):
		'''	Initialize the field

			@input formclass (forms.Form): Form class to be used for validating nested field data
			@input kw='formclass_kwargs': Dictionary of keyword arguments which can be forwarded to nested forms.
		'''
		self.formclass = kwargs.get('formclass', self.formclass)
		self.formclass_kwargs = kwargs.get('formclass_kwargs')
		super(NestedFormField, self).__init__(*args, **omit(kwargs, ('formclass', 'formclass_kwargs')))

		# Ensure that the formclass is not a subclass of modelform
		if not self.formclass:
			raise ConfigurationError('Unable to initialize nested form field, no formclass provided')
		if issubclass(self.formclass, forms.ModelForm):
			raise ConfigurationError('NestedFormField may only be used with django.Forms and django.Form subclasses')

	def to_python(self, value):
		'''	Create form instance to validate the field data
		'''
		pvalue = super(NestedFormField, self).prepare_value(value)

		if pvalue is not None:

			# Initialize form instance
			formclass_kwargs = self.formclass_kwargs or {}
			return self.formclass(pvalue, **formclass_kwargs)

		return pvalue

	def validate(self, value):
		'''	Validate nested form data
		'''
		if value is not None:
			
			try: errorlist = validate_nested_formdata(value)
			except Exception as err:
				# Raise validation error
				raise forms.ValidationError(self.error_messages.get('invalid_form_data'), code='invalid')

			if errorlist:
				raise GuruValidationError(self.error_messages.get('invalid_form_data'), code='invalid', details=errorlist)