// Backbone.js classes used for managing Guru Labs jQuery UI widgets


// Backbone.js classes used for managing Guru Labs toggle switches

// Global Variables and Data Structures - Toggle Switch
GuruLabs.toggleswitch_selector = '.guru-switch'

// Helper Methods
GuruLabs.toggleswitch_fieldnames = function(mform, toggleswitch_selector) {
	// 	Return an array of fieldnames from a form.
	// 	@input mform (jQuery element reference): The form (or form fieldset) that should
	//		be searched for form elements. Only children of "mform" will be searched.
	//	@input toggleswitch_selector (default=GuruLabs.toggleswitch_selector):
	//		The selector string which should be used to search for toggle switch controls.
	//		By default, it will use the selector string defined in the global variable
	//		GuruLabs.toggleswitch_selector (the same value used to initialize the
	//		GuruLabs.Views.ToggleSwitchManager).
	var fnames = [];
	toggleswitch_selector = toggleswitch_selector || GuruLabs.toggleswitch_selector;
	if (_.isUndefined(mform)) throw new Error('Please provide a reference to a valid '
		+ 'jQuery form element');
	mform.find(toggleswitch_selector).each(function() {
		var mcontrol = $(this);
		var fname = mcontrol.find('input').first().attr('name');
		if (!_.isUndefined(fname)) fnames.push(fname);
	});
	return fnames;
}

// Toggle Switch Manager View Classes

GuruLabs.Views.ToggleSwitchManager = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchManager: Used to initialize toggle switches

	toggleswitch_container_selector: GuruLabs.toggleswitch_selector,	// Class name for toggle container

	form_loaddata: true,	// Whether the data should be loaded from the view
	form_trackchanges: true,	// Whether the view should track switch changes

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	initialize: function(options) {
		options = options || {};
		var mview = this;
		
		// View options
		_.defaults(options, _.extend({}, 
			_.pick(this, 'form_loaddata', 'form_trackchanges', 'toggleswitch_fieldnames')));
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_fieldnames = options.toggleswitch_fieldnames;

		// Initialize toggle switch views
		_.each(this.toggleswitch_fieldnames, this.initToggleSwitch.bind(this));
	},

	initToggleSwitch: function(fieldname) {
		// Toggle switch container
		var taskswitch_container = this.$('[name='+fieldname+']')
			.parents(this.toggleswitch_container_selector);
		var taskswitch_view = new GuruLabs.Views.ToggleSwitchView({
			fieldname: fieldname,
			model: this.model,
			el: taskswitch_container,
			form_loaddata: this.form_loaddata,
			form_trackchanges: this.form_trackchanges,
		});
	},

});


GuruLabs.Views.ToggleSwitchView = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchView: Used to track changes in Guru Labs toggle switches

	fieldname: undefined,		// Model field name

	form_loaddata: true,		// Whether data values should be loaded form the form
	form_trackchanges: true,	// Whether the view should track switch changes

	initialize: function(options) {
		options = options || {};
		var mview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'form_loaddata', 'form_trackchanges')));
		this.fieldname = options.fieldname;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;

		if (this.form_loaddata) this.loadFormData();
	}, 

	loadFormData: function() {
		if (_.isUndefined(this.fieldname)) throw new Error('Fieldname for the view is not defined');
		this.model.attributes[this.fieldname] = this.$('input[type=radio]:checked').val();
		if (this.form_trackchanges) this.trackFormChange();
	},

	trackFormChange: function(fieldname, fcontrol) {
		var mview = this;
		this.$el.on('change', 'input[type=radio]', function(event){
			var control = $(this);
			mview.model.set(mview.fieldname, control.val());
		});
	},

});



// Backbone.js classes used for managing jQuery UI autocomplete search fields

GuruLabs.Collections.AutocompleteValueCollection = GuruLabs.Collections.BaseModelCollection.extend({
	model: GuruLabs.Models.BaseModel,
	json_output_type: 'id',
	json_output_serveronly: true,
});

GuruLabs.Views.AutocompleteFieldManager = GuruLabs.Views.BaseView.extend({
	// The autocomplete field manager is used on pages where there are many autocomplete
	// search fields. It can be used to initialize the different search managers/collections
	// and to connect them to a single model.

	// @option autocomplete_fieldnames: Field names to be used to instantiate autosearch widgets
	// @option apiref (jQuery Element): API reference element with search links for the
	//	autocomplete widgets which are to be instantiated
	// @option template_searchitem: Underscore microtemplate to be used for rendering autocomplete
	// 	search results

	autocomplete_container_selector: '.autocomplete-search', // Class name for autocomplete widget container
	autocomplete_control_selector: '.autocomplete-search', // Class name for the autocomplete input widget

	autocomplete_fieldnames: [],	// Fieldnames used to instantiate autosearch widgets

	template_searchitem: undefined,
	
	$apiref: undefined,

	initialize: function(options) {
		options = options || {};
		var autofieldmanager = this;

		// Autocomplete manager options
		_.defaults(options, _.extend({}, 
			_.pick(autofieldmanager, 'autocomplete_fieldnames', 'autocomplete_container_selector',
				'autocomplete_control_selector')));
		this.autocomplete_fieldnames = options.autocomplete_fieldnames || []; // Autocomplete fields
		this.$apiref = options.apiref;
		this.template_searchitem = options.template_searchitem; // Autocomplete search result item template 
		this.autocomplete_container_selector = options.autocomplete_container_selector;
		this.autocomplete_control_selector = options.autocomplete_control_selector;

		// Initialize autocomplete search manager
		_.each(this.autocomplete_fieldnames, this.initAutocompleteSearchManager.bind(this));
	},

	initAutocompleteSearchManager: function(fieldname) {

		// Reference to autocomplete widget container
		var autocomplete_container = this.$('[name='+fieldname+']')
			.parents(this.autocomplete_container_selector);

		// Initialize related item collection
		var related_items_collection = new GuruLabs.Collections.AutocompleteValueCollection(
			[], { modelname: fieldname, });
		this.model.addRelatedCollection(fieldname, related_items_collection)
		
		// Initialize autocomplete search manager
		if (!_.isUndefined(this.$apiref)) {
			var related_items_view = new GuruLabs.Views.AutocompleteSearchManager({
				fieldname: fieldname,
				collection: related_items_collection,
				model: this.model,
				el: autocomplete_container,
				searchurl: this.$apiref.attr('href-search-'+fieldname),
				template_searchitem: this.template_searchitem,
			});
			this.listenTo(related_items_view, 'notification:error', this.errorMessage.bind(this));
		}
	},

});


GuruLabs.Views.AutocompleteSearchManager = GuruLabs.Views.BaseView.extend({
	// Autocomplete search manager: Used to remotely query remote values and add
	// the results to a model related items collection

	fieldname: undefined,	// Model field name

	collection: undefined, // Related item collection where matching items should be added
	template_searchitem: undefined, // Template used to render search result items
	searchurl: undefined, // URL where search querries should be sent

	// UI Class Names
	autocomplete_selector: '.autocomplete-search', // Class name for autocomplete input widget
	autocomplete_results_selector: '.search-results', // Class name for search results list
	fieldvalue_list_selector: '.field-values', // Class name for the field values list
	fieldvalue_newitem_selector: '.new-value.empty-form', // Class name 

	// UI References
	$autocomplete_control: undefined, // Autocomplete input widget
	$search_resultslist: undefined, // Autocomplete search results list
	$fieldvalue_list: undefined, // Related items list
	$fieldvalue_newitem: undefined, // Blank new field item template, added to the view collection

	// Error messages and templates
	errormessage_alreadyselected: '<%= value %> has already been selected',	// Default template to use for error messages
	errortemplate_alreadyselected: undefined, // User defined template to use for error messages

	fieldvalue_model: GuruLabs.Models.BaseModel,
	
	initialize: function(options) {
		options = options || {};
		_.defaults(options, _.extend({},
			_.pick(this, 'fieldname', 'autocomplete_selector', 'autocomplete_results_selector',
				'fieldvalue_list_selector', 'fieldvalue_newitem_selector')));

		// Search manager reference
		var searchmanager = this;
		
		// Search manager options
		this.collection = options.collection;
		this.template_searchitem = options.template_searchitem;
		this.searchurl = options.searchurl;
		this.errortemplate_alreadyselected = options.errortemplate_alreadyselected;
		this.fieldname = options.fieldname;
		this.autocomplete_selector = options.autocomplete_selector;
		this.autocomplete_results_selector = options.autocomplete_results_selector;
		this.fieldvalue_list_selector = options.fieldvalue_list_selector;
		this.fieldvalue_newitem_selector = options.fieldvalue_newitem_selector;

		// Compile default error templates
		if (!_.isFunction(this.errortemplate_alreadyselected))
			this.errortemplate_alreadyselected = _.template(this.errormessage_alreadyselected);

		// UI References
		this.$autocomplete_control = this.$(this.autocomplete_selector);
		this.$search_resultslist = this.$(this.autocomplete_results_selector);
		this.$fieldvalue_list = this.$(this.fieldvalue_list_selector);
		this.$fieldvalue_newitem = this.$(this.fieldvalue_newitem_selector);
		
		// Initialize jQuery autocomplete widget
		if (this.$autocomplete_control.length > 0) {
			this.$autocomplete_control.autocomplete({
			 	minLength: 2,
				maxLength: 5,
				source: function(term, response) {
					$.post(searchmanager.searchurl, JSON.stringify(term), function(data){
						response(data.results);
					}, 'json');
				},
				select: function(event, ui) {
					if (!_.isUndefined(searchmanager.collection)) {
						// Check to see if model exists in collection
						if (_.isUndefined(searchmanager.collection.get(ui.item.id))) {
							// Create fieldvalue model
							fieldvalue_model = searchmanager.createFieldValueModel(ui.item);
							// Create a view for the fieldvalue
							var fieldvalue_el;
							if (!_.isUndefined(searchmanager.$fieldvalue_newitem)) {
								fieldvalue_el = searchmanager.$fieldvalue_newitem.clone();
							}
							fieldvalue_view = searchmanager.createFieldValueView(
								fieldvalue_el, fieldvalue_model);
							// Add fieldvalue model to the view collection
							searchmanager.addToCollection(fieldvalue_model);
						}
						// Model exists, notify the user
						else {
							searchmanager.errorMessage(
								searchmanager.errortemplate_alreadyselected(ui.item));
						}
					}
					// Clear the autocomplete control value
					searchmanager.$autocomplete_control.val(''); return false;
				},
				appendTo: searchmanager.$search_resultslist,
			}).data("ui-autocomplete")._renderItem = function( ul, item) {
				return $(searchmanager.renderSearchResponse(item)).prependTo(ul);
			};
		}

		// Add existing fieldvalues to the collection
		this.$('.field-value').each(function() {
			var control = $(this);
			// Initialize view
			var fieldvalue_view = new GuruLabs.Views.AutocompleteFileValueView({
				el: control,
			});
			// Add to collection
			searchmanager.addToCollection(fieldvalue_view.model);
		});
	},

	renderSearchResponse: function(item) {
		if (_.isFunction(this.template_searchitem)) return this.template_searchitem(item);
	},

	createFieldValueModel: function(searchitem) {
		// Create a field value item from a search result item
		return new this.fieldvalue_model({
			id: searchitem.id,
			value: searchitem.value,
			description: searchitem.description,
		});
	},

	createFieldValueView: function(fieldvalue_control, fmodel) {
		// Create a fieldvalue view from a fieldvalue item and (optional) jQuery element ref
		var fieldvalue_view = new GuruLabs.Views.AutocompleteFileValueView({
			model: fmodel, 
			el: fieldvalue_control,
		});
		if (!_.isUndefined(this.$fieldvalue_list)) {
			fieldvalue_view.render().$el.prependTo(this.$fieldvalue_list);
		}
		return fieldvalue_view;
	},

	addToCollection: function(fmodel) {
		// Add a fieldvalue model to the view collection
		if (!_.isUndefined(this.collection)) {
			if (!_.isUndefined(fmodel)) this.collection.add(fmodel);
		}
	},

});


GuruLabs.Views.AutocompleteFileValueView = GuruLabs.Views.BaseModelView.extend({
	// Autocomplete fieldvalue view : Used to manage (add/remove) field values to a fieldvalue list

	template_fieldvalue: undefined,
	remove_fieldvalue_selector: '.field_remove',
	fieldvalue_selectors: {
		'value' : '.label',
		'description' : '.description',
	},

	initialize: function(options) {
		options = options || {};
		_.defaults(options, _.extend({}, _.pick(this, 'remove_fieldvalue_selector')));
		// Modify events hash based on options
		this.events['click '+this.remove_fieldvalue_selector] = 'removeFieldValue';
		// Initialize fieldvalue model if none provided
		if (_.isUndefined(this.model)) this.initFieldValueModel();
		// Initialize events
		if (!_.isUndefined(this.model)) {
			this.listenTo(this.model, 'destroy', this.removeView.bind(this));
		}
	},

	events: {},

	render: function() {

		var fieldvalue_view = this;
		// Render view from an existing element
		if (this.$el.length > 0) {

			// Update field values
			this.updateFieldId();
			_.each(_.omit(this.model.toJSON(), 'id'), function(keyvalue, keyname){
				// Ensure that the selectors hash has the key name
				if (_.has(fieldvalue_view.fieldvalue_selectors, keyname)) {
					// Update the field with the appropriate value
					fieldvalue_view.updateFieldData(keyvalue, 
						fieldvalue_view.fieldvalue_selectors[keyname]);
				}
			});

			// Remove new fieldvalue classes
			this.$el.removeClass('new-value empty-form');
		}
		// Render view from template
		else if (!_.isUndefined(this.template_fieldvalue))
			this.$el.html(this.template_fieldvalue(this.model.toJSON()));

		// Initialize events
		this.delegateEvents(this.events);

		return this
	},

	initFieldValueModel: function() {
		var fieldvalue_view = this;
		if (!_.isUndefined(this.$el)) {
			if (fieldvalue_view.getFieldId() !== 'new') {
				// Create fieldvalue model
				fieldvalue_view.model = new GuruLabs.Models.BaseModel({
					id: fieldvalue_view.getFieldId(),
				});
				// Add fieldvalue data
				_.each(fieldvalue_view.fieldvalue_selectors, function(selector, keyname){
					fieldvalue_view.getFieldValue(keyname, selector);
				});
			}
		}
	},

	getFieldId: function() { return this.$el.attr('value'); },
	updateFieldId: function() { this.$el.attr('value', this.model.get('id')); },
	getFieldValue: function(keyname, selector) {
		this.model.set(keyname, this.$(selector).text());
	},
	updateFieldData: function(fieldvalue, selector) { this.$(selector).text(fieldvalue); },

	removeFieldValue: function(e) {
		e.preventDefault();
		if (!_.isUndefined(this.model)) this.model.trigger('destroy', this.model);
	},

});


// Backbone.js classes used for managing jQuery UI calendar widgets

// Global Variables and Data Structures
GuruLabs.calendar_widget_selector = '.datepicker'


// Calendar Widget Manager

GuruLabs.Views.CalendarWidgetManager = GuruLabs.Views.BaseView.extend({
	// Calendar Widget Manager: Used to initialize Guru Labs calendar widgets

	//	@option init_calendar (bool, default=true): Toggles whether initView should be called
	//		as part of view first initialization

	calendar_widget_container_selector: GuruLabs.calendar_widget_selector,
	init_calendar: true,

	initialize: function(options) {
		options = options || {};
		_.defaults(options, {
			calendar_widget_container_selector: this.calendar_widget_container_selector,
			init_calendar: this.init_calendar,
		});
		this.calendar_widget_container_selector = options.calendar_widget_container_selector;
		this.init_calendar = options.init_calendar;

		// Initialize calendar widgets
		if (this.init_calendar) this.initView();
	}, 

	initView: function() {
		this.$(this.calendar_widget_container_selector).datepicker({
			onSelect: function(datetext, inst) {
				console.log('Date changed: ', datetext);
			}
		});
	}

});