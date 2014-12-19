import six, logging, json, traceback

from django.db.models import Model
from django import forms
from django.forms.models import BaseInlineFormSet
from django.forms import widgets as django_widgets
from django.forms.utils import ErrorList, ErrorDict
from django.forms.models import model_to_dict

from django.template.loader import render_to_string
from django.template import Context

from django.utils.html import escape

from .. import apisettings as gapicodes
from ..helpers import gsetting, each
from ..errors import GuruValidationError, OperationError

from ..widgets import GuruSwitch, GuruAdminSwitch, BackboneGuruSwitch, BackboneGuruAdminSwitch, \
	AutocompleteSearch, AutocompleteSearchAdmin, GuruCalendarWidget


# Helper data structures
DATETIME_INPUT_FORMATS = gapicodes.GURU_DATESTRING_FORMATS + (gsetting('DATETIME_FORMAT'),) \
	+ gsetting('DATETIME_INPUT_FORMATS', tuple())


logger = logging.getLogger(__name__)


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



# Backbone Model Form Classes

class BackboneModelForm(forms.ModelForm):
	''' ModelForm subclass that can be used with frontend Backbone.js applications. Includes properties for 
		specifying field types. These can be used to initialize JavaScript widgets on the client.

		@property cid (str): Client ID generated by Backbone.js model. 
		@property render_template (str): Template to use when rendering the form.
	'''

	render_template = None

	def __init__(self, *args, **kwargs):
		''' Initialize Backbone.js model form, modifies field attributes to better work with Backbone.js applications
			
			* 	A model-fieldname attribute in cases where the form includes a prefix. By default, Backbone.js applications
				use the "name" attribute to retrieve an initialize JavaScript views. model-fieldname helps to maintain the
				client side model attributes without distortion in cases where a form prefix is being used.
		'''
		# If no error_class, specified, substitute BackboneErrorList for ErrorList
		if not kwargs.get('error_class'): kwargs['error_class'] = BackboneErrorList

		# Retrieve render template for form
		self.render_template = kwargs.pop('render_template', self.render_template)

		super(BackboneModelForm, self).__init__(*args, **kwargs)
		
		# Add a model fieldname property to form widgets if the form uses a prefix
		if self.prefix:
			for field_name, field in self.fields.items():
				if hasattr(field, 'widget'):
					field.widget.attrs.update({ gapicodes.API_FORM_FIELD_MODEL_FIELDNAME : field_name })
		
		# Retrieve client ID from form data (if included)
		if len(args) > 0:
			self.cid = args[0].get(gapicodes.API_CLIENT_ID)
		
		# Determine if there are any related model fields associated with form
		related_model_fields = filter(lambda fieldname: fieldname != '',
			form_fieldnames(self.fields, RelatedModelBaseField).split(' '))
		
		# Related form fields
		if len(related_model_fields) > 0:

			# Related model form data
			self.related_model_fields = True
			self.related_model_data = {}
			self.related_model_instances = {}

			# Include parent form reference and fieldnames for RelatedModelFields
			def parentform(formfield_name):
				'''	Add the form field name and a reference to the parent form to the field
				'''
				formfield = self.fields.get(formfield_name)
				if formfield:
					formfield.formfield_name = formfield_name
					formfield.parentform = self
			
			each(parentform, related_model_fields)

		else:
			
			# No related models associated with form
			self.related_model_fields = False
			self.related_model_data = None
			self.related_model_instances = None

	def render(self, template=None, jstemplate=False):
		'''	Render the form to HTML using a django template
			@input template (str): Template to use when rendering the form
			@input jstemplate (bool, default=False): Determines whether the form should
				be rendered with field values or placeholder tags which can be used for 
				client side rendering. For Backbone forms using Underscore microtemplates,
				these are '<%- fieldname %>'.
		'''
		if not template: template = self.render_template
		return render_to_string(template, {'form' : self})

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

	def save(self, *args, **kwargs):
		'''	Save the data associated with the form. For forms without related model fields, works the same
			as a Django form. For forms with related model forms, first generates and saves the parent model
			and then saves related model instances.
		'''
		
		# Filter related model field data
		if self.related_model_fields: self.filterRelatedModelData()

		# Save parent model
		gobject = super(BackboneModelForm, self).save(*args, **kwargs)

		# Save related model fields
		if self.related_model_data: self.saveRelatedModelData(gobject)

		return gobject

	def filterRelatedModelData(self):
		'''	Pull related field model data from the model cleaned_data array and return

			@returns (dict): Dictionary of related model data indexed to the fieldname
		'''
		if self.related_model_fields:
			if isinstance(self.related_model_data, dict):
				related_model_fields = filter(lambda fieldname: fieldname != '',
					form_fieldnames(self.fields, RelatedModelBaseField).split(' '))
				for rfieldname in related_model_fields:
					if rfieldname in self.cleaned_data.keys():
						self.related_model_data[rfieldname] = self.cleaned_data.pop(rfieldname)

		return self.related_model_data

	def saveRelatedModelData(self, gobject):
		'''	Save related model data back to an object instance
		'''
		if self.related_model_data:
			
			# Prepare related model data
			for rfieldname in self.related_model_data.keys():
				rfield = self.fields.get(rfieldname)
				self.related_model_instances[rfieldname] = rfield.prepareRelatedModelData(
					gobject, self.related_model_data.get(rfieldname, []))

			# Save parent object (if not already present in database)
			if not gobject.pk: gobject.save()
			
			# Save related models
			for rfieldname in self.related_model_data.keys():
				# Retrieve related model field
				rfield = self.fields.get(rfieldname)
				rfield.saveRelatedModelData(gobject, self.related_model_instances.get(rfieldname, []))


class BackboneModelInlineFormset(BaseInlineFormSet):
	'''	BaseInlineFormset subclass that can be used with frontend Backbone.js applications.
		Provides validation methods which can be used with JSON data.
	'''
	pass


class BackboneErrorList(ErrorList):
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


# Guru Labs Related Model Fields

class RelatedModelBaseField(forms.Field):
	'''	Form field used as base for related fields. Provides methods for creating form classes from models
		validating data, and converting data that has been submitted to Python. Additionally includes 
		virtual methods which need to be implemented in child classes in order for the field to be active.

		@virtual relatedModelLinkField: Retrieves the name of the related model's field, so that it can be
			omitted as a required field in generated form classes.
		@virtual saveRelatedModelData: Accept input data (as a form or list of forms), and save the form data
			to a model instance.
	'''

	pre_save = None
	modelform = None

	data_objectid_fieldname = 'id'
	model_objectid_fieldname = 'pk'

	def __init__(self, *args, **kwargs):
		'''	Initialize the form class. Should include either a modelform instance or a model class that can 
			be used to validate related model instances.

			@input kw='modelform': Modelform instance which should be used to validate the related model data.
			@input kw='modelclass': Model class which should be used to validate related model data.
		'''
		# Model and form class
		self._modelclass = kwargs.pop('modelclass', None)
		self.modelform = kwargs.pop('modelform', self.modelform)
		# Data and model primary key fields
		self.data_objectid_fieldname = kwargs.pop('data_objectid_fieldname', self.data_objectid_fieldname)
		self.model_objectid_fieldname = kwargs.pop('model_objectid_fieldname', self.model_objectid_fieldname)
		# Initialize field
		super(RelatedModelBaseField, self).__init__(*args, **kwargs)
		# Verify field compoennts
		if not self.modelclass and not self.modelform:
			raise ValueError('Unable to initialize the related model form, either a ' + 
				'model class or model form instance is required')
		self.formset = None

	@property
	def modelclass(self):
		return self._modelclass or getattr(getattr(self.modelform, 'Meta', None), 'model', None)

	def createModelFormClass(self, modelclass, exclude_fields=[]):
		''' Create a model form the model class
			@input modelclass: Model class for which the form should be created
		'''
		classattrs = { 'model' : modelclass }
		# Attributes to include in model
		if not exclude_fields: classattrs.update({ 'exclude' : exclude_fields })
		else: classattrs.update({ 'include' : '__all__' })
		modelform_class = type('ModelForm', (BackboneModelForm, ), {'Meta' : meta})
		return modelform_class

	def validate(self, value):
		'''	Validate related model instances
		'''
		def validate_related_modeldata(modelform_instance):
			'''	Validate instances of the related models
			'''
			if modelform_instance.is_valid(): return None
			# Compile error list
			errorlist =  { gapicodes.API_ERRORS : json.loads(modelform_instance.errors.as_json()) }
			if modelform_instance.instance.pk:
				# Update error list with object primary key
				errorlist.update({ self.data_objectid_fieldname : modelform_instance.pk })
			if getattr(modelform_instance, gapicodes.API_CLIENT_ID, None):
				# Update error list with object client ID
				errorlist.update({ gapicodes.API_CLIENT_ID : 
					getattr(modelform_instance, gapicodes.API_CLIENT_ID, None) })
			return errorlist

		try: vdata = filter(lambda v: v is not None, map(validate_related_modeldata, value))
		except Exception as err:
			# Raise validation error 
			raise forms.ValidationError('Unable to validate form data', code='invalid')

		if vdata: raise GuruValidationError('Unable to validate form data', code='invalid', details=vdata)

	def to_python(self, value):
		'''	Create form instanes for the form fields that can be used for form validation
		'''
		pvalue = super(RelatedModelBaseField, self).prepare_value(value)
		# Model form class to be used for data validation
		modelclass, modelform_class = self.modelclass, self.modelform
		if modelclass and not modelform_class:	# Generate form from model class
			try: related_link_field = self.relatedModelLinkField(modelclass)
			except: related_link_field = None
			modelform_class = self.createModelFormClass(modelclass,
				exclude_fields=[related_link_field] if related_link_field else [])
		elif not modelclass and modelform_class:	# Generate model class from form class
			modelclass = getattr(getattr(modelform_class, 'Meta', None), 'model', None)
		elif not modelclass and not modelform_class:
			raise OperationError('Unable to validate related model data, no model class or modelform class supplied')

		def generate_forminstance(fdata):
			'''	Generate form instances that can be used to validate related models
			'''
			# Attempt to retrieve existing instance of object
			try: gobject = modelclass.objects.get(pk=fdata.get(self.data_objectid_fieldname))
			except modelclass.DoesNotExist: gobject = None
			# Combine form data with model instance data
			vdata = model_to_dict(gobject) if gobject else {}
			vdata.update(fdata)
			modelform_instance = modelform_class(vdata, instance=gobject)
			return modelform_instance

		try: return map(generate_forminstance, pvalue)
		except Exception as err:
			raise forms.ValidationError('Invalid data format')

	def relatedModelLinkField(self, rmodelclass):
		raise NotImplementedError('relatedModelLinkField has not yet been implemented')

	def saveRelatedModelData(self, parent, formdata):
		raise NotImplementedError('saveRelatedModelData has not yet been implemented')


class RelatedModelField(RelatedModelBaseField):
	'''	Form field that can be used to validate data from a related model.

		@callback pre_save: Optional callback that can be defined on the model which is invoked
			prior to the model instance being saved. It provides access to the model instance
			being saved and the parent model instance. Useful for cleaning up or modifying related
			or parent properties prior to saving. Signature:
				@input parent (Django model instance): Parent model
				@input relatedmodel (Django model instance): Related model instance
	'''

	def relatedModelLinkField(self, rmodelclass):
		'''	Retrieve name of field which links parent and related model
			@input rmodelclass: Related model for which the link fieldname should be retrieved
		'''
		parent_modelclass = getattr(getattr(self.parentform, 'Meta', None), 'model', None)
		if parent_modelclass:
			
			# Retrieve related field manager from parent model class
			try:
				related_field_data = parent_modelclass._meta.get_field_by_name(getattr(self, 'formfield_name', ''))
				related_manager = related_field_data[0]
			except: related_manager = None

			# Retrieve related_manager field name
			if related_manager: return related_manager.field.name

		raise OperationError('Unable to retrieve related model link field name')

	def prepareRelatedModelData(self, parent, formdata):
		'''	Process form instances to model instances
		'''
		related_link_field = self.relatedModelLinkField(self.modelclass)
		
		def related_attach_data(rmodelinstance):
			# Add reference to parent model
			if getattr(rmodelinstance, related_link_field, None) != parent:
				setattr(rmodelinstance, related_link_field, parent)

		# Unpack model instances, attach related data
		modelinstances = [rform.save(commit=False) for rform in formdata]
		apply_object_operation(modelinstances,
			lambda modelinstance: apply_object_operation(modelinstance, related_attach_data))

		return modelinstances

	def saveRelatedModelData(self, parent, modelinstances):
		''' Save related model data back to an object instance
		'''
		def save_modelinstance(rmodelinstance):
			# Call pre_save callback
			if callable(getattr(self, 'pre_save', None)):
				getattr(self, 'pre_save')(parent, rmodelinstance)
			if hasattr(rmodelinstance, 'save'): rmodelinstance.save()

		# Generate related objects, attach related link field, save
		apply_object_operation(modelinstances, 
			lambda modelinstance: apply_object_operation(modelinstance, save_modelinstance))


class ManyToManyRelatedModelField(RelatedModelBaseField):
	'''	Form field that can be used to validate data from a model which is connected via ManyToMany field.
		@callback pre_save: Optional callback that can be defined on the model which is invoked prior
			to the model instance being saved. It provides access to the related model instance being saved
			and the model's "parent" instance. Useful for cleaning up or modifying related
			properties prior to saving. Signature:
				@input parent (Django model instance): "Parent" model to which the related model is associated
				@input relatedmodel (Django model instance): Related model instance
	'''
	def prepareRelatedModelData(self, parent, formdata):
		''' Process form instances to model instances
		'''
		return [rform.save(commit=False) for rform in formdata]

	def relatedModelLinkField(self, rmodelclass):
		return self.formfield_name

	def saveRelatedModelData(self, parent, modelinstances):
		''' Save related model data back to an object instance
		'''
		related_manager = getattr(parent, self.formfield_name, None)

		def save_modelinstance(rmodelinstance):
			# Call pre_save callback
			if callable(getattr(self, 'pre_save', None)):
				getattr(self, 'pre_save')(parent, rmodelinstance)
			if hasattr(rmodelinstance, 'save'): rmodelinstance.save()

		def related_many2many_relationship(rmodelinstance):
			if rmodelinstance not in related_manager.all():
				related_manager.add(rmodelinstance)

		# Generate related objects, attach to parent object
		apply_object_operation(modelinstances,
			lambda modelinstance: apply_object_operation(
				modelinstance, save_modelinstance, postop=related_many2many_relationship))