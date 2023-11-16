# Guru Labs Nested Forms: Utilities which allow for form instances to be nested inside one another.
# (For nested model forms see the classes in guru.forms.related.)
import json, logging, traceback, six

#Try and except added to keep backwards compatibility with older Python/Django versions
try:
    from collections.abc import Iterable
except ImportError:
    from collections import Iterable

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


class NestedFormPropertiesMixin(object):
	'''	Mixin which provides properties for initiailizing nested for subclasses.
	'''

	formclass = None

	default_error_messages = gextend(forms.Field.default_error_messages or {}, {
			'invalid_form_data': 'Unable to validate the form data'
		})

	def initNestedFormProperties(self, formclass=None, formclass_kwargs=None):
		'''	Initialize nested for properties

			@input formclass (forms.Form): Form class to be used for validating nested field data
			@input kw='formclass_kwargs': Dictionary of keyword arguments which can be forwarded to nested forms.
		'''
		self.formclass = formclass or self.formclass
		self.formclass_kwargs = formclass_kwargs

		# Ensure that the formclass is not a subclass of modelform
		if not self.formclass:
			raise ConfigurationError('Unable to initialize nested form field, no formclass provided')
		if issubclass(self.formclass, forms.ModelForm):
			raise ConfigurationError('NestedFormField may only be used with django.Forms and django.Form subclasses')


class NestedFormField(forms.Field, NestedFormPropertiesMixin):
	'''	Form field which can be used to validate a single copy of field data. Uses a child form to perform
		the validation. For validating multiple copies of field data use the MultipleNestedFormField.
	'''
	def __init__(self, *args, **kwargs):
		'''	Initialize the field
		'''
		super(NestedFormField, self).__init__(*args, **omit(kwargs, ('formclass', 'formclass_kwargs')))
		self.initNestedFormProperties(
			formclass=kwargs.get('formclass', None), formclass_kwargs=kwargs.get('formclass_kwargs', None))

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
				logger.debug(six.u('Unable to validate the nested field data. Error: %s\nTraceback: %s')
					% (err, traceback.format_exc()))

				# Raise validation error
				errkwargs = { 'code': 'invalid' }
				if isinstance(err, forms.ValidationError):
					errkwargs.update({ 'details': ', '.join(err) })

				# Raise validation error
				raise GuruValidationError(self.error_messages.get('invalid_form_data'), code='invalid')

			if errorlist:
				raise GuruValidationError(self.error_messages.get('invalid_form_data'), code='invalid', details=errorlist)

		else:
			super(NestedFormField, self).validate(value)


class MultipleNestedFormField(forms.Field, NestedFormPropertiesMixin):
	'''	Form field which can be used to validate multiple copies of field data. Uses a child form to perform
		the validation. For validating a single copy of field data, use the NestedFormField.
	'''
	def __init__(self, *args, **kwargs):
		super(MultipleNestedFormField, self).__init__(*args, **omit(kwargs, ('formclass', 'formclass_kwargs')))
		self.initNestedFormProperties(formclass=kwargs.get('formclass'), formclass_kwargs=kwargs.get('formclass_kwargs'))

	def to_python(self, value):
		'''	Create form instances to validate the field data
		'''
		pvalue = super(MultipleNestedFormField, self).prepare_value(value)

		# Return None when no values provided
		if pvalue is None: return pvalue

		# Ensure that the value is an iterable
		if not isinstance(pvalue, Iterable):
			raise forms.ValidationError(
				'Invalid container type for field data, containers must be a JSON array', code='invalid')

		return tuple(map(lambda fdata: self.formclass(fdata), pvalue))

	def validate(self, value):
		'''	Validate nested form data
		'''
		if value is not None:

			# Validate form data values
			try:

				# Ensure that there is at least one value in the list to be validated
				if len(value) < 1:
					raise forms.ValidationError('At least one set of field data is required', code='required')

				vdata = tuple(filter(lambda v: v is not None, map(lambda formval: validate_nested_formdata(formval), value)))

			# Catch any issues that occurred in form validation
			except Exception as err:
				logger.debug(six.u('Unable to validate the nested field data. Error: %s\nTraceback: %s')
					% (err, traceback.format_exc()))

				# Raise validation error
				errkwargs = { 'code': 'invalid' }
				if isinstance(err, forms.ValidationError):
					errkwargs.update({ 'details': ', '.join(err) })

				raise GuruValidationError(self.error_messages.get('invalid_form_data'), **errkwargs)

			if vdata:
				raise GuruValidationError(self.error_messages.get('invalid_form_data'), code='invalid', details=vdata)
		else:
			super(MultipleNestedFormField, self).validate(value)
