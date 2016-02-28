import six, logging, json, traceback, copy

from django.db.models import Model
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
from ..helpers import gsetting, each, pick, omit, gextend, create_token
from ..errors import GuruValidationError, OperationError, ConfigurationError

from ..widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget

from .helpers import form_fields, form_fieldnames, widget_fields, widget_fieldnames, apply_object_operation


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


# Fields designed for working with built-in models

class UserModelChoiceField(forms.ModelChoiceField):
	'''	Custom ModelChoiceField designed to work with the built-in Django user model which allows
		for the field value to either be the model primary key (ModelChoiceField default) or 
		a secondary field. By default the username is used for secondary field lookup. It is possible
		to alter the field by modifying the user_field_lookup property of the class.
	'''

	user_field_lookup = 'username'

	def __init__(self, *args, **kwargs):
		self.user_field_lookup = kwargs.pop('user_field_lookup', self.user_field_lookup)
		super(UserModelChoiceField, self).__init__(*args, **kwargs)

	def to_python(self, value):
		'''	Attempt to retrieve the user model using the username (first) or primary key (second)
		'''
		try: return self.queryset.get(**{self.user_field_lookup or 'pk': value})
		except (ValueError, TypeError, self.queryset.model.DoesNotExist): pass
		except Exception as err: raise err
		return super(UserModelChoiceField, self).to_python(value)

