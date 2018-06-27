import six, json

from django.forms import widgets as django_widgets

from ..errors import OperationError, GuruFormError
from ..helpers import each

DJANGO_TEXT_FIELDS = (django_widgets.TextInput, django_widgets.NumberInput,
	django_widgets.EmailInput, django_widgets.URLInput, django_widgets.PasswordInput,
	django_widgets.Textarea, django_widgets.Select)

# Validation helper methods

def validate_form_data(forminstance):
	'''	Validate the form data. Throws an operation error with the form errors attached 
		if unable to validate the form data.

		@input forminstance (django.forms.Form): Form instance to be validated

		@returns bool (result of forminstance.is_valid()), throws operation error if the
			form data is invalid. The form errors will be attached to the 
			OperationError.details property.
	'''
	vresult = forminstance.is_valid()
	if not vresult:
		raise GuruFormError('Unable to validate form instance data',
			details=json.loads(forminstance.errors.as_json()))
	return vresult


# Helper methods for retrieving widgets and widget field names

def form_fields(fields, fieldclass, inheritance=True):
	'''	Retrieve a list of form fields associated with a particular field class
		@input fields (dictionary): Dictionary of form fields to be search for instances of the field class
		@input fieldclass (form field class): Form field class to search for
		@input inheritance (bool, default=True): Use isinstance (which supports for checking for inheritance)
			When checking for the type of form field class. When False, performs a simple type check wihout
			taking into account parent classes.
		@returns space separated list of form fields for the specific form field type
	'''
	typecheck = isinstance if inheritance else lambda field, fieldclass: type(field) in list(fieldclass)
	return [ fieldval for fieldname, fieldval in six.iteritems(fields) if typecheck(fieldval, fieldclass) ]


def form_fieldnames(fields, fieldclass, inheritance=True):
	'''	Retreive a list of form fieldnames associated with a particular field class
	'''
	typecheck = isinstance if inheritance else lambda field, fieldclass: type(field) in list(fieldclass)
	return  ' '.join([ fieldname for fieldname, fieldval in six.iteritems(fields) if typecheck(fieldval, fieldclass) ])


def widget_fields(fields, widgetclass, field_widget_property='widget', inheritance=True):
	'''	Retrieve a list of all form fields associated with a specific form widget class
		@input fields (dictionary): Dictionary of form fields to be searched for instances of the widget class
		@input widgetclass (Widget class): Widget class to search for
		@input inheritance (bool, default=True): Use isinstance (which supports for checking for inheritance)
			when checking for the type of widget class. When False, performs a simple type check without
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


def form_widget_text_fieldnames(forminstance, textfield_classes=DJANGO_TEXT_FIELDS):
	''' Space separated list of the form text input fields which match the classes included in textfield_classes.
		
		@input forminstance: Django form instance from which the fields should be retrieved. (Works with both forms.Form
			and with forms.ModelForm instances.)
		@input textfield_classes (tuple of list, default=(django.forms.widgets.TextInput, 
			django.forms.widgets.NumberInput, django.forms.widgets.EmailInput, django.forms.widgets.URLInput, 
			django.forms.widgets.PasswordInput, django.forms.widgets.Textarea)): A tuple or list of the text field classes

		@returns str: Space separated list of the text input fields
	'''
	return widget_fieldnames(forminstance.fields, textfield_classes, 
		prefix=(forminstance.prefix if forminstance.prefix else ''), inheritance=False)


# Helper functions for working with form instances

def apply_object_operation(robject, operation, preop=None, postop=None, containers=(tuple, list)):
	'''	Helper method which can be used to apply an operation to an object instance or an iterable 
		(list, tuple) of model instances
		@input rmodelinstance (model instance, or tuple/list of model instances)
		@input operation: Operation to be applied
		@callback preop (function): Callback function which fires prior to the operation being saved. Accepts a reference
			to the model being saved as an input.
		@callback postop (function): Callback function which fires after the model has been saved. Accepts a reference
			to the model being saved as an input.
		@input containers (classes which may contain model instances)
	'''
	if type(robject) in list(containers):
		# Unpack iterables
		each(lambda robjectinstance: apply_object_operation(robjectinstance, operation, preop, postop), robject)
	else:
		# Apply operations
		if callable(preop): preop(robject)
		operation(robject)
		if callable(postop): postop(robject)


def database_model_instance(instance):
	'''	Retrieve a version of the model from the database, returns None if not able
		to retrieve the model instance from the database.
		
		@input instance (model instance): Model instance for which the database/presave instance
			should be retrieved
		
		@returns database model instance or None
	'''
	if instance.pk:
		try: instance_db = type(instance).objects.get(pk=instance.pk)
		except type(instance).DoesNotExist: instance_db = None
	else: instance_db = None
	
	return instance_db
