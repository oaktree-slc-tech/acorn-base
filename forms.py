from django import forms
from django.conf import settings

from .widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget

def widget_fieldnames(fields, widgetclass, field_widget_property='widget'):
	''' Retrieve a space separated list of all fieldnames associated with a specific widget class
		@input fields (dictionary): Dictionary of form fields to be searched for instances of the widget class
		@input widgetclass (Widget Class): Widget class to search for
		@returns space separated list of the field names for the specified widget class
	'''
	widget_fieldnames = [ fieldname for fieldname in fields.keys()
		if isinstance(getattr(fields.get(fieldname), field_widget_property, None), widgetclass) ]
	return ' '.join(widget_fieldnames)


class BackboneModelForm(forms.ModelForm):
	''' ModelForm subclass that can be used with frontend Backbone.js applications. Includes properties for 
		specifying field types. These can be used to initialize JavaScript widgets on the client.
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
		return widget_fieldnames(self.fields, AutocompleteSearch) or self.autocomplete_admin_fieldnames

	@property
	def toggleswitch_fieldnames(self):
		''' Space separated list of all Guru Switch fields in the form
		'''
		return widget_fieldnames(self.fields, (GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch))

	@property
	def calendar_fieldnames(self):
		'''	Space separated list of all calendar widget fieldnames associated with the form
		'''
		return widget_fieldnames(self.fields, GuruCalendarWidget)