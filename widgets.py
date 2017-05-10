# Guru Labs Widget Sets
import logging

from django import forms
from django.conf import settings
from django.utils.safestring import mark_safe
from django.utils.encoding import force_text
from django.utils.html import format_html

from django.core.urlresolvers import reverse, NoReverseMatch

from .errors import ConfigurationError
from . import apisettings as gapicodes

logger = logging.getLogger(__name__)


# Asset Lists

# Site Core JS - JavaScript assets used on all Guru Labs sites
UNDERSCORE_JS = (settings.STATIC_URL + 'js/core/underscore-min.js',)
JQUERY_JS = ( settings.STATIC_URL + 'js/core/jquery-min.js', )
JQUERY_UI_JS = ( settings.STATIC_URL + 'js/core/backbone-min.js', )

BASE_JS = UNDERSCORE_JS + JQUERY_JS + JQUERY_UI_JS + (
		settings.STATIC_URL + 'js/core/jquery-ui.min.js',
	)

# JavaScript Plugins used on all Guru Labs sites
BASE_JS_PLUGINS = (
		settings.STATIC_URL + 'js/core/jquery.browser.js',
		settings.STATIC_URL + 'js/core/jquery.cookie.js',
		settings.STATIC_URL + 'js/core/guru.ajax-init.js',
	)

# Base Backbone.js Models
BASE_BACKBONE_JS = (
		settings.STATIC_URL + 'js/base/base.models.js',
		settings.STATIC_URL + 'js/base/base.views.js',
	)

# Base Backbone.js Models and Views - Admin
BASE_BACKBONE_JS_ADMIN = (
		settings.STATIC_URL + 'js/base/admin.base.models.js',
		settings.STATIC_URL + 'js/base/admin.base.views.js',
	)

# Base Init Script
ADMIN_BASE_FUNCTIONS = (
		settings.STATIC_URL + 'js/base/admin.base.js',
	)

# Noty - Notifications (Deprecated)
NOTY_JS = (
		settings.STATIC_URL + 'js/noty/jquery.noty.js',
		settings.STATIC_URL + 'js/noty/layouts/bottom.js',
		settings.STATIC_URL + 'js/noty/themes/default.js',
	)

# Guru Labs Notifications
NOTIFICATIONS_JS = (
		settings.STATIC_URL + 'js/notifications/guru.notifications.js',
	)

MLIGHTBOX_JS = (
		settings.STATIC_URL + 'js/mlightbox/mlightbox.js',
	)

# Autocomplete Search - Backbone.js Views
AUTOCOMPLETE_BACKBONE_JS = (
		settings.STATIC_URL + 'js/base/base.widgets.views.js',  
	)

# Toggle Switch - Backbone.js Views
GURUSWITCH_JS = (
		settings.STATIC_URL + 'js/base/base.widgets.views.js',
	)

# Calendar/Datepicker Widget - Backbone.js Views
CALENDAR_BACKBONE_JS = (
		settings.STATIC_URL + 'js/base/base/widgets.views.js',
	)

# Admin Site Base CSS
ADMIN_BASE_CSS = (
		settings.STATIC_URL + 'css/guru.admin.css', 
	)


# Helper Methods

def class_options_string(attrs):
	class_options = []
	for field in attrs.keys():
		field_val = attrs.get(field)
		fieldstr = '%s="%s"' % (str(field), str(field_val))
		class_options.append(fieldstr)

	return ' '.join(class_options)


def append2class(attrs, class_args=[]):
	'''Append a list of additional class names to the attributes for the element'''
	if attrs.get('class'): class_args.insert(0, attrs.get('class'))
	attrs['class'] = ' '.join(class_args)



# Custom Form Widget Classes


# Autocomplete Search

AUTOSEARCH_INPUT_BASE = '\n'.join((
		'''<div id="%(autocomplete_id)s" class="%(autocomplete_class)s">''',
		'''<input %(autocomplete_attrs)s type="text" />''',
		'''<ul class="%(autocomplete_results_class)s"></ul>''',
		'''<ul class="%(autocomplete_fieldvalues_class)s">\n%(autocomplete_fieldvalues)s</ul>''',
		'''</div>''',
	))
AUTOCOMPLETE_FIELDVALUE_BASE = '''<li data-value=%(autocomplete_option_value)s class=%(autocomplete_option_class)s>\n''' \
	+ '''<div class="data-label">%(autocomplete_option_label)s</div>\n''' \
	+ '''<a class="%(autocomplete_option_remove_class)s" href="#"></a></li>\n'''


def legacy_render_option(field_instance, selected_choices, option_value, option_label, 
		option_python_template='<option value="{}"{}>{}</option>'):
	'''	Django 1.11 introduced a new API for rendering custom widgets based on Django templates.
		This method is used by several Widget subclasses to handle changes in the API while rendering
		options for widgets based on HTML Selects. Over time, these subclasses should be re-written 
		to make use of the behavior of the new API.

		@input field_instance: Field instance being rendered
		@input selected_choices: Choice values to be rendered
		@input option_value: Value for the option being rendered
		@input option_label: Label for the option being rendered
	'''
	if option_value is None:
		option_value = ''

	option_value = force_text(option_value)

	if option_value in selected_choices:
		selected_html = mark_safe(' selected="selected"')
		
		if not field_instance.allow_multiple_selected:
			
			# Only allow for a single selection.
			selected_choices.remove(option_value)
	else:
		selected_html = ''

	return format_html(option_python_template, option_value, selected_html, force_text(option_label))



class AutocompleteSearch(forms.CheckboxSelectMultiple):
	'''	Widget which can be used to render an autocomplete search box and options

		@attribute search_endpoint (str, default=None): Attribute of the field which can be used
			to dynamically retrieve the search endpoint. Can be declared on the class or provided
			as a constructor argument.
	'''
	search_endpoint = None

	classtag = 'autocomplete-search'
	item_classtag = 'field-value'
	searchresults_tag = 'search-results'
	fieldvalues_tag = 'field-values'
	removevalue_tag = 'field-remove'

	placeholder_text_default = 'Enter search text'

	autocomplete_search_template = AUTOSEARCH_INPUT_BASE
	autocomplete_fieldvalue_template = AUTOCOMPLETE_FIELDVALUE_BASE

	include_empty_option = True

	class Media:
		css = {
			'all' : ADMIN_BASE_CSS,
		}
		js = BASE_JS + BASE_JS_PLUGINS + BASE_BACKBONE_JS + AUTOCOMPLETE_BACKBONE_JS

	def __init__(self, *args, **kwargs):
		
		# Filter parent arguments
		parent_argdefaults = {'choices' : []}
		parent_args = dict([ (keyname, kwargs.get(keyname, parent_argdefaults.get(keyname))) 
			for keyname in parent_argdefaults.keys() ])
		
		# Initailize parent
		super(AutocompleteSearch, self).__init__(*args, **parent_args)
		self.attrs.update(kwargs.get('attrs', {}))

		# AutocompleteSearch options
		for optionname in ('classtag', 'item_classtag', 'searchresults_tag', 'fieldvalues_tag', 'removevalue_tag',
			'autocomplete_search_template', 'autocomplete_fieldvalue_template', 'include_empty_option', 'search_endpoint'):
			if kwargs.get(optionname):
				setattr(self, optionname, kwargs.get(optionname))

	@property
	def url_search(self):
		'''	URL endpoint which the autocomplete search uses to retrieve matches to search queries. The default
			implementation attempts to return the URL of the search endpoint. If the URL can't be retrieved, None
			is returned.
		'''
		try: return reverse(self.search_endpoint)
		except NoReverseMatch: return None

	def autocomplete_fieldvalue_context(self, fieldvalue, fieldlabel='', item_classtag=None, removevalue_tag=None):
		''' Generate a dictionary to be merged with the object autocomplete_fieldvalue_template. Provides a starting
			point for injecting additional data into the HTML rendered by the widget.
			@input fieldvalue: Value for which the fieldvalue template is being rendered
			@input fieldlabel (str): Label for field value
			@input item_classtag (str): Class string which should apply to the field value as a whole
			@input removevalue_tag (str): Class string which applies to the "remove value" link
			@returns dictionary which can be merged with a fieldvalue template
		'''
		if not item_classtag:
			item_classtag = self.item_classtag
		if not removevalue_tag:
			removevalue_tag = self.removevalue_tag
		return {
			'autocomplete_option_value' : fieldvalue,
			'autocomplete_option_class' : '"%s"' % item_classtag,
			'autocomplete_option_label' : fieldlabel,
			'autocomplete_option_remove_class' : removevalue_tag,
		}

	def autocomplete_search_context(self, fieldname, attrs, fieldvalues='', autocomplete_id=None):
		'''	Generate a dictionary which is merged with the object autocomplete_search_template. Provides a starting
			point for injecting additional data into the HTML rendered by the widget.
			@input fieldname (str): Name of the field for which the HTML is being rendered
			@input attrs (dictionary): Dictionary of HTML attributes
			@input fieldvalues (str, default=''): HTML string rendered for the autocomplete search field values
			@input autocomplete_id (str, default='gurusearch_fieldname'): Field ID to be added 
		'''
		if not autocomplete_id:
			autocomplete_id = 'gurusearch_%s' % fieldname
		if self.url_search:
			attrs.update({ gapicodes.API_SEARCH_URL: self.url_search })
		search_context = {
			'autocomplete_class' : self.classtag,
			'autocomplete_attrs' : class_options_string(attrs),
			'autocomplete_id' : autocomplete_id,
			'autocomplete_fieldvalues' : fieldvalues,
			'autocomplete_results_class' : self.searchresults_tag,
			'autocomplete_fieldvalues_class' : self.fieldvalues_tag,
		}
		return search_context

	def autocomplete_search_fieldoptions(self, field_values=[]):
		'''	Returns a dictionary of field option labels indexed to their value
			@input field_values (iterable): Iterable of field values which can be used to 
				limit the number of model instances retrieved from the choices queryset
		'''
		if field_values: option_choices = self.choices.queryset.filter(pk__in=field_values)
		else: option_choices = self.choices.queryset
		return dict((optionmodel.pk, str(optionmodel)) for optionmodel in option_choices)

	def render_option(self, selected_choices, option_value, option_label):
		'''	Render the autocomplete search field option
		'''
		return legacy_render_option(self, selected_choices, option_value, option_label)

	def render(self, *args, **kwargs):
		'''	Render the autocomplete Search field name and value
		'''
		# Retrieve autocomplete field name and field values
		if args:
			fname, fvalues = args
		else:
			fname, fvalues = kwargs.get('name'), kwargs.get('value')
		
		# Provide a viable default set of values
		if not fvalues: fvalues = []
		attrs = kwargs.get('attrs', {})
		attrs['name'] = fname
		attrs.update(self.attrs)
		append2class(attrs, [self.classtag,])
		if not attrs.get('placeholder'): attrs['placeholder'] = self.placeholder_text_default

		# Currently selected options
		fselections = []
		foptions = self.autocomplete_search_fieldoptions(fvalues)
		for fvalue in fvalues:
			if fvalue in foptions.keys():
				fselections.append(self.autocomplete_fieldvalue_template \
					% self.autocomplete_fieldvalue_context(fvalue, foptions[fvalue]))
		
		# Render a blank placeholder to be used by the frontend client
		if self.include_empty_option:
			fselections.append(self.autocomplete_fieldvalue_template \
				% self.autocomplete_fieldvalue_context('"new"', item_classtag=' '.join((self.item_classtag, 'new-value', 'empty-form'))))

		return mark_safe(self.autocomplete_search_template % self.autocomplete_search_context(fname, attrs, '\n'.join(fselections)))


class AutocompleteSearchAdmin(AutocompleteSearch):

	class Media:
		js = BASE_JS + BASE_JS_PLUGINS + ADMIN_BASE_FUNCTIONS + BASE_BACKBONE_JS \
			+ BASE_BACKBONE_JS_ADMIN + AUTOCOMPLETE_BACKBONE_JS


# Guru Labs Styled Switch


GURU_LENGTH_OPTIONS = { 3 : 'switch-three', 4 : 'switch-four', 5 : 'switch-five', 6: 'switch-six' }
GURU_SWITCH_BASE = '''<div %(switch_class_options)s >
%(switch_options)s
<span class="slide-button"></span>
</div>'''
GURU_OPTION_BASE = '''<input id="switch_%(id)s_choiceid_%(model_value)s" name="%(name)s" value="%(model_value)s" type="radio" %(active)s>
<label for="switch_%(id)s_choiceid_%(model_value)s" onclick="">%(input_value)s</label>'''

class GuruSwitch(forms.RadioSelect):
	'''CSS3 Styled Switch'''

	def __init__(self, *args, **kwargs):
		'''Initialize Checkbox Widget'''
		super(forms.RadioSelect, self).__init__(*args, **kwargs)
		self.switch_html5_class = 'guru-switch guru-emboss blue'
		self.base_template = GURU_SWITCH_BASE
		self.option_template = GURU_OPTION_BASE

	def render(self, name, value, attrs={}, choices=()):
		'''Render the markup for the widget'''

		attrs.update(self.attrs)
		append2class(attrs, [self.switch_html5_class,])

		if not choices: choices = self.choices
		switch_options = []
		for choice in choices:
			active = ''
			if value == choice[0]: active = 'checked'
			if attrs.get('id'): switch_name = attrs.get('id')
			else: switch_name = name
			option_markup = self.option_template % {'id' : switch_name, 
				'name' : name, 'active' : active, 
				'model_value' : choice[0], 'input_value' : choice[1]}
			switch_options.append(option_markup)

		if len(choices) > 2:
			attrs['class'] = ' '.join((attrs.get('class', ''), GURU_LENGTH_OPTIONS[len(choices)]))

		# Add additional classes for switches with more than two choices
		switch_options = {
			'switch_options' : ''.join(switch_options),
			'switch_class_options' : self.switchClassOptionsString(attrs),
		}

		switch_markup = unicode(self.base_template % switch_options)
		return mark_safe(switch_markup)

	def switchClassOptionsString(self, attrs): return class_options_string(attrs)


class GuruAdminSwitch(GuruSwitch):

	class Media:
		css = {
			'all' : ADMIN_BASE_CSS,
		}


class BackboneGuruSwitch(GuruSwitch):
	''' Guru Labs styled switch which can be used with Backbone.js models
	'''

	class Media:
		js = BASE_JS + BASE_JS_PLUGINS +  BASE_BACKBONE_JS + GURUSWITCH_JS


class BackboneGuruAdminSwitch(GuruAdminSwitch):

	class Media:
		css = {
			'all' : ADMIN_BASE_CSS
		}


# Calendar Widget / Date Picker

class GuruCalendarWidget(forms.DateInput):

	class Media:
		css = {
			'all' : ADMIN_BASE_CSS,
		}
		js = BASE_JS + BASE_JS_PLUGINS + BASE_BACKBONE_JS + CALENDAR_BACKBONE_JS
