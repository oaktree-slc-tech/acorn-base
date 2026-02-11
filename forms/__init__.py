from .helpers import form_fields, form_fieldnames, widget_fields, widget_fieldnames, apply_object_operation
from .base import GuruCoreInlineFormset, DATETIME_INPUT_FORMATS
from .related import GuruCoreForm, RelatedModelField, ManyToManyRelatedModelField, create_modelform_class
from .nested import NestedFormField
from .backbone import BackboneModelForm, BackboneModelFormset, BackboneModelInlineFormset
from .fields import OrderedModelMultipleChoiceField, UserModelChoiceField



class GuruBaseForm(GuruCoreForm):
	'''	Base form class used in Acorn applications. Provides logic to populate default/initial
		values for required fields which may not be been provided with the form data.
	'''
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)

		for fname, field in self.fields.items():

			# Add default/initial values to data for required fields which may not 
			# have been provided with the form data.
			if field.required and field.initial and not self.data.get(fname):
				self.data[fname] = field.initial