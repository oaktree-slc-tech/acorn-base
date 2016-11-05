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
from ..helpers import gsetting, each, omit
from ..errors import GuruValidationError, OperationError

from ..widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget

from .base import GuruCoreErrorList, GuruCoreModelFormset, GuruCoreInlineFormset, \
	FormFieldnamesMixin, GuruFormWidgetModelFieldnameAttr
from .related import GuruCoreForm
from .helpers import form_fields, form_fieldnames, widget_fields, widget_fieldnames, apply_object_operation, \
	form_widget_text_fieldnames
from .jstemplates import JavaScriptMicroTemplateBoundField

BACKBONE_MICROTEMPLATE_OPEN_TAG = '<%'
BACKBONE_MICROTEMPLATE_CLOSE_TAG = '%>'


# Backbone Model Form Classes

class BackboneJSFormMixin(object):
	'''	Mixin class which provides the form properties needed to render JS forms for Backbone.js.

		Mixin features: 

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

		When used in a form class, initJSFormProperties should be called as part of the form class constructor,
		prior to calling the parent form classes constructor (either via super or directly).

		The mixin should be used alongside backboneform_get_item (helper method), which should be used to override
		the form class's __getitem__ method.
	'''
	render_template = None
	render_jstemplate = False
	render_jstemplate_templateclass = JavaScriptMicroTemplateBoundField

	def initJSFormProperties(self, *args, **kwargs):
		'''	Initialize JavaScript form properties required by the mixin. 
		'''
		self.render_template = kwargs.pop('render_template', self.render_template)
		self.render_jstemplate = kwargs.pop('render_jstemplate', self.render_jstemplate)
		self.render_jstemplate_templateclass = kwargs.pop('render_jstemplate_templateclass', self.render_jstemplate_templateclass)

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


class BackboneForm(forms.Form, BackboneJSFormMixin, FormFieldnamesMixin, GuruFormWidgetModelFieldnameAttr):
	''' Form subclass that can be used with frontend Backbone.js applications. Includes helper methods
		and properties for specifying the types of fields available in a form and for rendering the
		field to a JavaScript microtemplate available for use in frontend clients (Backbone compatible features
		provided via the BackboneJSFormMixin)
	'''
	def __init__(self, *args, **kwargs):
		'''	Initialize Backbone.js model form, modifies field attributes to work better with Backbone.js applications

			* 	A model-fieldname attribute in cases where the form includes a prefix. By default, Backbone.js applications
				use the "name" attribute to retrieve an initialize JavaScript views. model-fieldname helps to maintain the
				client side model attributes without distortion in cases where a form prefix is being used.
		'''
		# Initialize JavaScript properties for the form
		self.initJSFormProperties(*args, **kwargs)
		super(BackboneForm, self).__init__(*args, **omit(kwargs, 
			('render_template', 'render_jstemplate', 'render_jstemplate_templateclass')))
		self.initWidgetModelFieldnameAttrs()

	def __getitem__(self, name):
		'''	Return a BoundField (data and field) with the given name. If render_jstemplate is True,
			returns a JavaScript template bond field, which can be used to generate a JS microtemplate
			useful for client-side operations.
		'''
		# Retrieve field, apply js template
		field = self.fields.get(name)
		if field is None:
			raise KeyError("Key %r not found in '%s'" % (name, type(self).__name__))

		# Mark render_jstemplate property of widget
		if hasattr(field, 'widget'):
			field.widget.render_jstemplate = self.render_jstemplate

		# Render field as bound JS template class
		if self.render_jstemplate:
			return self.render_jstemplate_templateclass(self, field, name)

		# Return default bound field
		return super(BackboneForm, self).__getitem__(name)


class BackboneModelForm(GuruCoreForm, BackboneJSFormMixin, FormFieldnamesMixin):
	''' ModelForm subclass that can be used with frontend Backbone.js applications. Includes helper methods and 
		properties for specifying the types of fields available in a form, managing related models, and for rendering
		the field to a JavaScript microtemplate avaialble for use in frontend clients (Backbone compatible features
		provided via the BackboneJSFormMixin).
	'''

	def __init__(self, *args, **kwargs):
		''' Initialize Backbone.js model form, modifies field attributes to better work with Backbone.js applications
			
			* 	A model-fieldname attribute in cases where the form includes a prefix. By default, Backbone.js applications
				use the "name" attribute to retrieve an initialize JavaScript views. model-fieldname helps to maintain the
				client side model attributes without distortion in cases where a form prefix is being used.
		'''
		# Initialize JavaScript properties for the form
		self.initJSFormProperties(*args, **kwargs)
		super(BackboneModelForm, self).__init__(*args, **omit(kwargs, 
			('render_template', 'render_jstemplate', 'render_jstemplate_templateclass')))

	def __getitem__(self, name):
		'''	Return a BoundField (data and field) with the given name. If render_jstemplate is True,
			returns a JavaScript template bond field, which can be used to generate a JS microtemplate
			useful for client-side operations.
		'''
		# Retrieve field, apply js template
		field = self.fields.get(name)
		if field is None:
			raise KeyError("Key %r not found in '%s'" % (name, type(self).__name__))

		# Mark render_jstemplate property of widget
		if hasattr(field, 'widget'):
			field.widget.render_jstemplate = self.render_jstemplate

		# Render field as bound JS template class
		if self.render_jstemplate:
			return self.render_jstemplate_templateclass(self, field, name)

		# Return default bound field
		return super(BackboneModelForm, self).__getitem__(name)


class BackboneModelFormset(GuruCoreModelFormset):
	'''	BaseModelFormset subclass that can be used with frontend Backbone.js applications.
		Provides validation methods which can be used with JSOn data, and convenience methods
		for rendering forms as JS templates.
	'''
	pass


class BackboneModelInlineFormset(GuruCoreInlineFormset):
	'''	BaseInlineFormset subclass that can be used with frontend Backbone.js applications.
		Provides validation methods which can be used with JSON data, and convenience methods 
		for rendering forms as JS templates.
	'''
	pass
