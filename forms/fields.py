from django import forms
from django.utils.encoding import force_text

from ..helpers.utils.general import unique_ordered_sequence

# Form Fields

class OrderedMultipleChoiceField(forms.ModelMultipleChoiceField):
	'''	Model choice field implementation which preserves the order of the elements
	'''
	def _check_values(self, form_value):
		'''	Given a list of possible PK values, return an iterable of the corresponding objects.
			Raises a ValidationError if a given value is invalid (not a valid PK, not in the queryset).
		'''
		# Create an iterable 
		form_value_unique = frozenset(form_value)
		models_db = super(OrderedMultipleChoiceField, self)._check_values(form_value)

		# Map the validated models from the database into the correct order
		def order_models(model_id):
			return next((dbmodel for dbmodel in models_db if dbmodel.pk == force_text(model_id)))

		return list(map(order_models, unique_ordered_sequence(form_value)))