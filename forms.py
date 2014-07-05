from django import forms
from django.conf import settings

from .widgets import GuruSwitch, BackboneGuruSwitch, AutocompleteSearch


class BackboneModelForm(forms.ModelForm):
	''' ModelForm subclass that can be used with frontend Backbone.js applications

		@property autocomplete_fieldnames: Space separated list of all autocomplete search
			fields in the form
		@property toggleswitch_fieldnames: Space separated list of all Guru Switch fields in
			the form
	'''

	@property
	def autocomplete_fieldnames(self):
		''' Space separated list of all autocomplete search fields in the form
		'''
		autocomplete_fieldnames = [ fieldname for fieldname in self.fields.keys()
			if isinstance(getattr( getattr(self.fields.get(fieldname), 'widget', None), 
				'widget', None), AutocompleteSearch) ]
		return ' '.join(autocomplete_fieldnames)

	@property
	def toggleswitch_fieldnames(self):
		''' Space separated list of all Guru Switch fields in the form
		'''
		toggleswitch_fieldnames = [ fieldname for fieldname in self.fields.keys()
			if isinstance(getattr(self.fields.get(fieldname), 'widget', None), BackboneGuruSwitch)]
		return ' '.join(toggleswitch_fieldnames)