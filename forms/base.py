import six, logging, json, traceback, copy

from django.db.models import Model, Q
from django import forms
from django.forms.models import BaseInlineFormSet, BaseModelFormSet
from django.forms import widgets as django_widgets
from django.forms.utils import ErrorList, ErrorDict
from django.forms.models import model_to_dict

from django.template.loader import render_to_string
from django.template import Context

from django.utils.html import mark_safe

from django.utils.html import escape

from guru.forms.helpers import validate_form_data

from .. import apisettings as gapicodes
from ..db import DJANGO_MODEL_FIELD_MAPPINGS
from ..helpers import gsetting, each, pick, omit, gextend, create_token
from ..errors import GuruValidationError, OperationError, ConfigurationError

from ..widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget

from .helpers import form_fields, form_fieldnames, widget_fields, widget_fieldnames, apply_object_operation, \
	form_widget_text_fieldnames


# Helper data structures
DATETIME_INPUT_FORMATS = tuple(set(gapicodes.GURU_DATESTRING_FORMATS + (gsetting('DATETIME_FORMAT'),) \
	+ tuple(gsetting('DATETIME_INPUT_FORMATS', tuple()))))


logger = logging.getLogger(__name__)


class GuruCoreModelFormset(BaseModelFormSet):
	''' BaseModelFormset subclass that can be used with frontend Backbone.js or Angular applications.
		Provides validation methods which can be used with JSON data.
	'''
	pass


class GuruCoreInlineFormset(BaseInlineFormSet):
	'''	BaseInlineFormset subclass that can be used with frontend Backbone.js or Angular applications.
		Provides validation methods which can be used with JSON data.
	'''
	pass


class GuruCoreErrorList(ErrorList):
	''' Child class of ErrorList 
	'''
	def get_json_data(self, escape_html=False):
		errors = []
		for error in self.as_data():
			message = list(error)[0]
			json_data = {
				'message' : escape(message) if escape_html else message,
				'code' : error.code or '',
			}
			if getattr(error, 'details', None):
				json_data.update({ 'details' : getattr(error, 'details') })
			errors.append(json_data)
		return errors


class GuruFormWidgetModelFieldnameAttr(object):
	'''	Form mixin which provides a method capable of adding a `model-fieldname` widget
		property to the fields of forms which utilize a prefix.
	'''
	def initWidgetModelFieldnameAttrs(self):
		if self.prefix:
			for field_name, field in self.fields.items():
				if hasattr(field, 'widget'):
					field.widget.attrs.update({ gapicodes.API_FORM_FIELD_MODEL_FIELDNAME : field_name })


class FormFieldnamesMixin(object):
	'''	Form mixin which provides the autocomplete_fieldnames, toggleswitch_fieldnames, calendar_fieldnames, 
		and form_fieldnames properties.	
	'''
	@property
	def autocomplete_admin_fieldnames(self):
		'''	Space separated list of all autocomplete search fields in an admin form
		'''
		autocomplete_fieldnames = [ fieldname for fieldname in self.fields.keys()
			if isinstance(getattr( getattr(self.fields.get(fieldname), 'widget', None),
				'widget', None), AutocompleteSearch) ]
		return ' '.join(autocomplete_fieldnames)

	@property
	def autocomplete_fieldnames(self):
		''' Space separated list of all autocomplete search fields in the form
		'''
		return widget_fieldnames(self.fields, AutocompleteSearch, prefix=(self.prefix if self.prefix else '')) \
			or self.autocomplete_admin_fieldnames

	@property
	def toggleswitch_fieldnames(self):
		''' Space separated list of all Guru Switch fields in the form
		'''
		return widget_fieldnames(self.fields, (GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch),
			prefix=(self.prefix if self.prefix else ''))

	@property
	def calendar_fieldnames(self):
		'''	Space separated list of all calendar widget fieldnames associated with the form
		'''
		return widget_fieldnames(self.fields, GuruCalendarWidget, prefix=(self.prefix if self.prefix else ''))

	@property
	def form_fieldnames(self):
		'''	Space separated list of all form compatible input fields associated with the form class
			(TextInput, NumberInput, EmailInput, URLInput, PasswordInput, Textarea)
		'''
		return form_widget_text_fieldnames(self)