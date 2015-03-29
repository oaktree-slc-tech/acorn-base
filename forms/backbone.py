import six, logging, json, traceback

from django.db.models import Model
from django import forms
from django.forms.models import BaseInlineFormSet
from django.forms import widgets as django_widgets
from django.forms.utils import ErrorList, ErrorDict
from django.forms.models import model_to_dict

from django.template.loader import render_to_string
from django.template import Context

from django.utils.html import mark_safe

from django.utils.html import escape

from .. import apisettings as gapicodes
from ..helpers import gsetting, each
from ..errors import GuruValidationError, OperationError

from ..widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget

from .base import GuruCoreForm, GuruCoreErrorList, GuruCoreInlineFormset
from .helpers import form_fields, form_fieldnames, widget_fields, widget_fieldnames, apply_object_operation
from .jstemplates import JavaScriptMicroTemplateBoundField


# Backbone Model Form Classes

class BackboneModelForm(GuruCoreForm):
	''' ModelForm subclass that can be used with frontend Backbone.js applications. Includes helper methods and 
		properties for specifying the types of fields available in form, managing related models, and for rendering
		the field to a JavaScript microtemplate avaialble for use in frontend clients.

		Form features:

		* 	Specifying fields available in the form. Includs helper properties for retrieving the names of field types.
			These can be used to initialize JavaScript widgets on the client.
		* 	Includes render methods that can be used to render the form using an internal template, and properties
			that toggle whether the form should be rendered with field values (from an attached model instance)
			or JavaScript microtemplate placeholder tags, for use in client-side rendering.
		
		@property render_template (str): Template to use when rendering the form.
		@property render_jstemplate (bool, default=False): Toggles whether the form should be rendered with
			values (jstemplate=False) or with JavaScript template placeholder values. When True,
			fields will be returned with a bound JavaScript template BoundField rather than a data BoundField. 
		@property render_jstemplate_templateclass (default=JavaScriptMicroTemplateBoundField): JavaScript template
			BoundField that should be used to render the data.
	'''

	render_template = None
	render_jstemplate = False
	render_jstemplate_templateclass = JavaScriptMicroTemplateBoundField

	def __init__(self, *args, **kwargs):
		''' Initialize Backbone.js model form, modifies field attributes to better work with Backbone.js applications
			
			* 	A model-fieldname attribute in cases where the form includes a prefix. By default, Backbone.js applications
				use the "name" attribute to retrieve an initialize JavaScript views. model-fieldname helps to maintain the
				client side model attributes without distortion in cases where a form prefix is being used.
		'''
		# If no error_class, specified, substitute GuruCoreErrorList for ErrorList
		if not kwargs.get('error_class'): kwargs['error_class'] = GuruCoreErrorList

		# Retrieve render template for form
		self.render_template = kwargs.pop('render_template', self.render_template)
		self.render_jstemplate = kwargs.pop('render_jstemplate', self.render_jstemplate)
		self.render_jstemplate_templateclass = kwargs.pop('render_jstemplate_templateclass', self.render_jstemplate_templateclass)

		super(BackboneModelForm, self).__init__(*args, **kwargs)
		

	def __getitem__(self, name):
		'''	Return a BoundField (data and field) with the given name. If render_jstemplate is True,
			returns a JavaScript template bond field, which can be used to generate a JS microtemplate
			useful for client-side operations.
		'''
		# Retrieve field, apply js template
		field = self.fields.get(name)
		if field is None:
			raise KeyError("Key %r now found in '%s'" % (name, self.__class__.__name__))

		# Mark render_jstemplate property of widget
		if hasattr(field, 'widget'):
			field.widget.render_jstemplate = self.render_jstemplate

		# Render field as bound JS template class
		if self.render_jstemplate:
			return self.render_jstemplate_templateclass(self, field, name)

		# Return default bound field
		return super(BackboneModelForm, self).__getitem__(name)

	def render(self, template=None, jstemplate=False):
		'''	Render the form to HTML using a django template
			@input template (str): Template to use when rendering the form
			@input jstemplate (bool, default=False): Determines whether the form should
				be rendered with field values or placeholder tags which can be used for 
				client side rendering. For Backbone forms using Underscore microtemplates,
				these are '<%- fieldname %>'.
		'''
		# Render default options
		if not template: template = self.render_template
		
		# JS template flags
		if jstemplate is None:
			jstemplate, form_jstemplate = self.render_jstemplate, self.render_jstemplate
		else: form_jstemplate = self.render_jstemplate
		
		# Render form html
		self.render_jstemplate = jstemplate 	# Set form render options
		formhtml = render_to_string(template, {'form' : self})	# Render to HTML
		self.render_jstemplate = form_jstemplate	# Restore form default
		return formhtml

	def as_jstemplate(self):
		'''	Return the form rendered as a JavaScript microtemplate
		'''
		return self.render(jstemplate=True)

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
		form_fields = widget_fieldnames(self.fields, (django_widgets.TextInput, django_widgets.NumberInput,
			django_widgets.EmailInput, django_widgets.URLInput, django_widgets.PasswordInput,
			django_widgets.Textarea), prefix=(self.prefix if self.prefix else ''), inheritance=False)
		return form_fields


class BackboneModelInlineFormset(GuruCoreInlineFormset):
	'''	BaseInlineFormset subclass that can be used with frontend Backbone.js applications.
		Provides validation methods which can be used with JSON data, and convenience methods 
		for rendering forms as JS templates.
	'''
	pass