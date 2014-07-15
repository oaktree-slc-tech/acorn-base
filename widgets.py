# Guru Labs Widget Sets

from django import forms
from django.conf import settings
from django.utils.safestring import mark_safe


# Asset Lists

# Site Core JS - JavaScript assets used on all Guru Labs sites
BASE_JS = (
        settings.STATIC_URL + 'js/jquery/jquery-min.js',
        settings.STATIC_URL + 'js/jquery/underscore-min.js',
        settings.STATIC_URL + 'js/jquery/backbone-min.js',
        settings.STATIC_URL + 'js/jquery/jquery-ui.min.js',
    )

# JavaScript Plugins used on all Guru Labs sites
BASE_JS_PLUGINS = (
        settings.STATIC_URL + 'js/jquery/jquery.browser.js',
        settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
        settings.STATIC_URL + 'js/jquery/guru.ajax-init.js',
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

# Noty - Notifications
NOTY_JS = (
        settings.STATIC_URL + 'js/noty/jquery.noty.js',
        settings.STATIC_URL + 'js/noty/layouts/bottom.js',
        settings.STATIC_URL + 'js/noty/themes/default.js',
    )

# MLightbox Assets - Lightbox
# MLIGHTBOX_CSS = (
#        settings.STATIC_URL + 'js/mlightbox/css/mlightbox.css',
#        settings.STATIC_URL + 'js/mlightbox/css/mlightbox.animate.css',
#    )
# MLIGHTBOX_CSS_ADMIN = (
#        settings.STATIC_URL + 'js/mlightbox/css/admin.lightbox.css',
#    )
MLIGHTBOX_JS = (
        settings.STATIC_URL + 'js/mlightbox/mlightbox.js',
    )

# Autocomplete Search - Backbone.js Views
AUTOCOMPLETE_BACKBONE_JS = (
        settings.STATIC_URL + 'js/base/autocomplete.search.views.js',  
    )

# Toggle Switch - Backbone.js Views
GURUSWITCH_JS = (
        settings.STATIC_URL + 'js/base/toggleswitch.views.js',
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


AUTOSEARCH_INPUT_BASE = '''<div id="%(autocomplete_id)s" class="%(autocomplete_class)s">\n''' \
	+ '''<input %(autocomplete_attrs)s type="text" />\n'''\
	+ '''<ul class="%(autocomplete_results_class)s"></ul>\n''' \
	+ '''<ul class="%(autocomplete_fieldvalues_class)s">\n%(autocomplete_fieldvalues)s</ul>\n'''\
	+ '''</div>'''
AUTOCOMPLETE_OPTION_BASE = '''<li value=%s class=%s>\n''' \
	+ '''<div class="label">%s</div>\n''' \
	+ '''<a class="%s" href="#"></a></li>\n'''


class AutocompleteSearch(forms.CheckboxSelectMultiple):

    classtag = 'autocomplete-search'
    item_classtag = 'field-value'
    searchresults_tag = 'search-results'
    fieldvalues_tag = 'field-values'
    removevalue_tag = 'field_remove'

    placeholder_text_default = 'Enter search text'

    class Media:
    	css = {
        'all' : ADMIN_BASE_CSS,
        }
        js = BASE_JS + AUTOCOMPLETE_BACKBONE_JS

    def __init__(self, *args, **kwargs):
        # Filter parent arguments
        parent_argdefaults = {'choices' : []}
        parent_args = dict([ (keyname, kwargs.get(keyname, parent_argdefaults.get(keyname))) 
            for keyname in parent_argdefaults.keys() ])
        # Initailize parent
        super(AutocompleteSearch, self).__init__(*args, **parent_args)
        self.attrs.update(kwargs.get('attrs', {}))

    def render(self, *args, **kwargs):
        
        # Autocomplete attributes
        fname, fvalues = args
        if not fvalues: fvalues = []
        attrs = kwargs.get('attrs', {})
        attrs['name'] = fname
        attrs.update(self.attrs)
        append2class(attrs, [self.classtag,])
        if not attrs.get('placeholder'): attrs['placeholder'] = self.placeholder_text_default

        # Currently selected options
        fselections = []
        foptions = dict([choice for choice in self.choices])
        for fvalue in fvalues:
        	if fvalue in foptions.keys():
        		fselections.append(AUTOCOMPLETE_OPTION_BASE \
        			% (fvalue, self.item_classtag, foptions[fvalue], self.removevalue_tag))
        fselections.append(AUTOCOMPLETE_OPTION_BASE \
            % ('"new"', '"%s"' % ' '.join((self.item_classtag, 'new-value', 'empty-form')), 
                '', self.removevalue_tag))

        foutput = AUTOSEARCH_INPUT_BASE % {
        	'autocomplete_class' : self.classtag,
        	'autocomplete_attrs' : self.autosearchClassOptionsString(attrs),
        	'autocomplete_id' : 'gurusearch_%s' % fname,
        	'autocomplete_fieldvalues' : '\n'.join(fselections),
        	'autocomplete_results_class' : self.searchresults_tag,
        	'autocomplete_fieldvalues_class' : self.fieldvalues_tag,
        }
        return foutput

    def autosearchClassOptionsString(self, attrs): return class_options_string(attrs)


# Custom Form Widget Classes

GURU_LENGTH_OPTIONS = { 3 : 'switch-three', 4 : 'switch-four', 5 : 'switch-five' }
GURU_SWITCH_BASE = '''<div %(switch_class_options)s >
%(switch_options)s
<span class="slide-button"></span>
</div>'''
GURU_OPTION_BASE = '''<input id="switch_%(id)s_choiceid_%(model_value)s" name="%(name)s" value="%(model_value)s" type="radio" %(active)s>
<label for="switch_%(id)s_choiceid_%(model_value)s" onclick="">%(input_value)s</label>'''

class GuruSwitch(forms.RadioSelect):
    '''CSS3 Styled Switch'''

    # class Media:
    #    css = {
    #        'all' : GURUSWITCH_CSS,
    #    }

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
        js = BASE_JS + GURUSWITCH_JS


class BackboneGuruAdminSwitch(GuruAdminSwitch):

    class Media:
        css = {
            'all' : ADMIN_BASE_CSS
        }