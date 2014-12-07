import six

from django import forms
from django.forms.models import BaseInlineFormSet
from django.forms import widgets as django_widgets

from . import apisettings as gapicodes
from .helpers import gsetting

from .widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget


# Helper data structures
DATETIME_INPUT_FORMATS = gapicodes.GURU_DATESTRING_FORMATS + (gsetting('DATETIME_FORMAT'),) \
	+ gsetting('DATETIME_INPUT_FORMATS', tuple())


# Helper methods for retrieving widgets and widget field names

def widget_fields(fields, widgetclass, field_widget_property='widget', inheritance=True):
	'''	Retrieve a list of all form fields associated with a specific form widget class
		@input fields (dictionary): Dictionary of form fields to be searched for instanes of the widget class
		@input widgetclass (Widget class): Widget class to search for
		@input inheritance (bool, default=true): Use isinstance (which supports for checking for inheritance)
			when checking for the type of widget class. When false, just performs a simple type check without
			taking into account parent classes.
		@returns list of form fields for the specified widget class
	'''
	typecheck = isinstance if inheritance else lambda field, widgetclass: type(field) in list(widgetclass)
	return [ fieldval for fieldname, fieldval in six.iteritems(fields)
		if typecheck(getattr(fieldval, field_widget_property, None), widgetclass) ]


def widget_fieldnames(fields, widgetclass, field_widget_property='widget', prefix='',
		template='%(prefix)s-%(fieldname)s', inheritance=True):
	''' Retrieve a space separated list of all fieldnames associated with a specific widget class
		@input fields (dictionary): Dictionary of form fields to be searched for instances of the widget class
		@input widgetclass (Widget Class): Widget class to search for
		@input inheritance (bool, default=true): Use isinstance (which supports for checking for inheritance)
			when checking for the type of widget class. When false, just performs a simple type check without
			taking into account parent classes.
		@returns space separated list of the field names for the specified widget class
	'''
	typecheck = isinstance if inheritance else lambda field, widgetclass: type(field) in list(widgetclass)
	widget_fieldnames = [ (template % ({ 'prefix' : prefix, 'fieldname' : fieldname}) if prefix else fieldname)
		for fieldname in fields.keys()
			if typecheck(getattr(fields.get(fieldname), field_widget_property, None), widgetclass) ]
	return ' '.join(widget_fieldnames)


class BackboneModelForm(forms.ModelForm):
	''' ModelForm subclass that can be used with frontend Backbone.js applications. Includes properties for 
		specifying field types. These can be used to initialize JavaScript widgets on the client.
	'''

	def __init__(self, *args, **kwargs):
		''' Initialize Backbone.js model form, modifies field attributes to better work with Backbone.js applications
			
			* 	A model-fieldname attribute in cases where the form includes a prefix. By default, Backbone.js applications
				use the "name" attribute to retrieve an initialize JavaScript views. model-fieldname helps to maintain the
				client side model attributes without distortion in cases where a form prefix is being used.
		'''
		super(BackboneModelForm, self).__init__(*args, **kwargs)
		if self.prefix:
			for field_name, field in self.fields.items():
				if hasattr(field, 'widget'):
					field.widget.attrs.update({ gapicodes.API_FORM_FIELD_MODEL_FIELDNAME : field_name })					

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


class BackboneModelInlineFormset(BaseInlineFormSet):
	'''	BaseInlineFormset subclass that can be used with frontend Backbone.js applications.
		Provides validation methods which can be used with JSON data.
	'''

	def _construct_form(self, i, **kwargs):
		'''	Remove the prefix added by the BaseInlineFormSet
		'''
		return super(BackboneModelInlineFormset, self)._construct_form(i, **kwargs)