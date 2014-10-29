// Backbone.js classes used for managing Guru Labs jQuery UI widgets


// Backbone.js classes used for managing Guru Labs toggle switches

// Global Variables and Data Structures - Toggle Switch
GuruLabs.toggleswitch_selector = '.guru-switch, .switch'

// Helper Methods
GuruLabs.toggleswitchFieldnames = function(mform, toggleswitch_selector) {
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

	//	@option init_toggleswitch_fields (bool, default=true): Controls whether initView should be
	//		called as part of the view initialization
	//	@option form_loaddata (bool, default=true): Controls whether data should be added to the model
	//		from the view as part of initialization. When true, the toggle switch value will be added
	//		to the model attributes as part of initialization. (Passed to child views.)
	//	@option form_trackchanges (bool, default=true): Controls whether the view should track changes
	//		to the underlying HTML widget. When true, when the onchange event of child views fires, 
	//		the model attribute will be updated.

	//	@signal 'toggleswitch:view:init' fieldname (str), toggleswitch view (GuruLabs.Views.ToggleSwitchView):
	//		Triggered when a toggle switch view is initialized

	init_toggleswitch_fields: true,

	toggleswitch_container_selector: GuruLabs.toggleswitch_selector,	// Class name for toggle container

	form_loaddata: true,	// Whether the data should be loaded from child views
	form_trackchanges: true,	// Whether the view should track switch changes

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	initialize: function(options) {
		options = options || {};
		var mview = this;
		
		// View options
		_.defaults(options, _.extend({}, 
			_.pick(this, 'init_toggleswitch_fields', 
				'form_loaddata', 'form_trackchanges', 
				'toggleswitch_fieldnames')));
		this.init_toggleswitch_fields = options.init_toggleswitch_fields;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_fieldnames = options.toggleswitch_fieldnames;

		// Initialize view and toggleswitch fields
		if (this.init_toggleswitch_fields) this.initView();
	},

	initView: function() {
		// Initialize UI references and toggle switch fields
		_.each(this.toggleswitch_fieldnames, this.initToggleSwitch.bind(this));
	},

	initToggleSwitch: function(fieldname) {
		// Toggle switch container
		var taskswitch_container = this.$('[name='+fieldname+']')
			.parents(this.toggleswitch_container_selector);
		if (taskswitch_container.length > 0) {
				var taskswitch_view = new GuruLabs.Views.ToggleSwitchView({
				fieldname: fieldname,
				model: this.model,
				el: taskswitch_container,
				form_loaddata: this.form_loaddata,
				form_trackchanges: this.form_trackchanges,
			});
			this.trigger('toggleswitch:view:init', fieldname, taskswitch_view);
		}
	},

});


GuruLabs.Views.ToggleSwitchView = GuruLabs.Views.BaseView.extend({
	// 	ToggleSwitchView: Used to track changes in Guru Labs toggle switches. The toggle switch view
	//	may be used with either a radio toggle switch (Guru Labs style switches) or with a checkbox style
	//	switch.

	//	@property init_toggleswitch (bool, default=true): Toggles whether initView should be called as part
	//		of the view's first initialization. When false, initView must be called manually.

	//	@property button_type (str, 'checkbox' or 'radio'): The type of input managed by the view. Set durin
	//		initView to either 'checkbox' or 'radio'.

	fieldname: undefined,		// Model field name

	form_loaddata: true,		// Whether data values should be loaded form the form
	form_trackchanges: true,	// Whether the view should track switch changes

	init_toggleswitch: true,	// Toggles whether the toggle switch should be initialized as part of view init

	button_type: undefined,		// Type of input: checkbox or radio button

	initialize: function(options) {
		options = options || {};
		var mview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'init_toggleswitch' , 'form_loaddata', 'form_trackchanges')));
		this.fieldname = options.fieldname;
		this.init_toggleswitch = options.init_toggleswitch;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;

		if (this.init_toggleswitch) this.initView();
	},

	initView: function() {
		// 	Initialize the view
		//	1. Determine the type of switch
		//	2. Load form data (if form_loadata=true)
		//	3. Enable track changes (if form_trackchanges=true)

		// Initialize view and determine type of switch
		if (this.$('input[type=radio]').length > 0) this.button_type = 'radio';
		else if (this.$('input[type=checkbox]').length > 0) this.button_type = 'checkbox';
		else throw new Error('initView: Invalid checkbox widget. This view may only be used '
			+ 'with radio group and checkbox based CSS toggle buttons.');

		// Load form data and endable track changes
		if (this.form_loaddata) this.loadFormData();
	},

	events: {
		'change input[type=radio]' : 'updateModelProperty',
		'change input[type=checkbox]' : 'updateModelProperty',
	},

	loadFormData: function() {
		if (_.isUndefined(this.fieldname)) throw new Error('Fieldname for the view is not defined');
		if (this.button_type == 'radio') {
			// Set value for radio box button
			this.model.attributes[this.fieldname] = this.$('input[type=radio]:checked').val();
		} else if (this.button_type == 'checkbox') {
			// Set value for checkbox button
			this.model.attributes[this.fieldname] = this.$('input[type=checkbox]').is(':checked');
		}
	},

	updateModelProperty: function(event) {
		if (this.form_trackchanges) {
			var control = $(event.target);
			if (this.button_type == 'radio') this.model.set(this.fieldname, control.val());
			else if (this.button_type == 'checkbox') this.model.set(this.fieldname, control.is(':checked'));
		}
	}

});



// Backbone.js classes used for managing jQuery UI autocomplete search fields
GuruLabs.autocomplete_selector = '.autocomplete-search'

GuruLabs.Collections.AutocompleteValueCollection = GuruLabs.Collections.BaseModelCollection.extend({
	model: GuruLabs.Models.BaseModel,
	json_output_type: 'id',
	json_output_serveronly: true,
});


GuruLabs.Views.AutocompleteFieldManager = GuruLabs.Views.BaseView.extend({
	// The autocomplete field manager is used on pages where there are many autocomplete
	// search fields. It can be used to initialize the different search managers/collections
	// and to connect them to a single model.

	//	@option init_autocomplete_fields (bool, default=true): Controls whether initView should be
	//		called as part of view initialization
	// 	@option autocomplete_fieldnames: Field names to be used to instantiate autosearch widgets
	// 	@option apiref (jQuery Element): API reference element with search links for the
	//		autocomplete widgets which are to be instantiated
	// 	@option template_searchitem: (_.template function, required): Template used for rendering autocomplete
	//		search results

	//	@signal 'autocomplete:view:init' fieldname (str), autocomlete manager view (GuruLabs.Views.AutocompleteSearchManager):
	//		Triggered when an autocomplete manager view is initialized

	init_autocomplete_fields: true,

	autocomplete_container_selector: GuruLabs.autocomplete_selector, // Class name for autocomplete widget container
	autocomplete_control_selector: GuruLabs.autocomplete_selector, // Class name for the autocomplete input widget

	autocomplete_fieldnames: [],	// Fieldnames used to instantiate autosearch widgets

	template_searchitem: undefined,
	
	$apiref: undefined,

	initialize: function(options) {
		options = options || {};
		var autofieldmanager = this;

		// Autocomplete manager options
		_.defaults(options, _.extend({}, 
			_.pick(autofieldmanager, 'init_autocomplete_fields', 
				'autocomplete_fieldnames', 'autocomplete_container_selector',
				'autocomplete_control_selector')));
		this.init_autocomplete_fields = options.init_autocomplete_fields;
		this.autocomplete_fieldnames = options.autocomplete_fieldnames || []; // Autocomplete fields
		this.$apiref = options.apiref;
		this.template_searchitem = options.template_searchitem; // Autocomplete search result item template 
		this.autocomplete_container_selector = options.autocomplete_container_selector;
		this.autocomplete_control_selector = options.autocomplete_control_selector;

		// Verify that all view components are available
		if (!_.isFunction(this.template_searchitem)) {
			throw new Error('AutocompleteFieldManager: Search item result template not provided to view.');
		}

		// Initialize view and Autocomplete search fields
		if (this.init_autocomplete_fields) this.initView();
	},

	initView: function() {
		// Initialize UI references and autocomplete fields
		_.each(this.autocomplete_fieldnames, this.initAutocompleteSearchManager.bind(this));
	},

	initAutocompleteSearchManager: function(fieldname) {

		// Reference to autocomplete widget container
		var autocomplete_container = this.$('[name='+fieldname+']')
			.parents(this.autocomplete_container_selector);
		if (autocomplete_container.length > 0) {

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
				// Listen for signals for child views
				this.listenTo(related_items_view, 'notification:error', this.errorMessage.bind(this));
				this.trigger('autocomplete:view:init', fieldname, related_items_view);
			}
		}

	},

});


GuruLabs.Views.AutocompleteSearchManager = GuruLabs.Views.BaseView.extend({
	// Autocomplete search manager: Used to remotely query remote values and add
	// the results to a model related items collection

	//	@option init_autocomplete (bool, default=true): Toggles whether initView should be called
	//		as part of the view's first initialization. When false, initView must be called manually.

	//	@signal 'autocomplete:search:result:select', result: Triggered when an autocomplete search result
	//		is selected from the list. First argument is the jQuery UI result object.

	fieldname: undefined,	// Model field name

	init_autocomplete: true,

	collection: undefined, // Related item collection where matching items should be added
	template_searchitem: undefined, // Template used to render search result items
	searchurl: undefined, // URL where search querries should be sent

	// UI Class Names
	autocomplete_selector: GuruLabs.autocomplete_selector, // Class name for autocomplete input widget
	autocomplete_results_selector: '.search-results', // Class name for search results list
	fieldvalue_list_selector: '.field-values', // Class name for the field values list
	fieldvalue_selector: '.field-value',	// Class name for individual field values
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
			_.pick(this, 'fieldname', 'init_autocomplete', 'autocomplete_selector', 'autocomplete_results_selector',
				'fieldvalue_list_selector', 'fieldvalue_selector', 'fieldvalue_newitem_selector')));

		// Search manager reference
		var searchmanager = this;
		
		// Search manager options
		this.collection = options.collection;
		this.template_searchitem = options.template_searchitem;
		this.searchurl = options.searchurl;
		this.errortemplate_alreadyselected = options.errortemplate_alreadyselected;
		this.fieldname = options.fieldname;
		this.init_autocomplete = options.init_autocomplete;
		this.autocomplete_selector = options.autocomplete_selector;
		this.autocomplete_results_selector = options.autocomplete_results_selector;
		this.fieldvalue_list_selector = options.fieldvalue_list_selector;
		this.fieldvalue_selector = options.fieldvalue_selector;
		this.fieldvalue_newitem_selector = options.fieldvalue_newitem_selector;

		// Compile default error templates
		if (!_.isFunction(this.errortemplate_alreadyselected))
			this.errortemplate_alreadyselected = _.template(this.errormessage_alreadyselected);

		// View signals
		this.listenTo(this, 'autocomplete:search:result:select', this.searchResultSelect.bind(this));

		if (this.init_autocomplete) this.initView();

	},

	initView: function() {
		// Initialize view, create autocomplete search widget
		var searchmanager = this;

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
						searchmanager.trigger('autocomplete:search:result:select', ui.item);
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
		this.$(this.fieldvalue_selector).each(function() {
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

	searchResultSelect: function(searchresult) {
		console.log('Search result selected: ', searchresult)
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

	//	@option init_calendar_fields (bool, default=true): Toggles whether initView should be called
	//		as part of view first initialization. When false, initView must be called manually.
	
	//	@option form_loaddata (bool, default=true): Controls whether data should be added to the
	//		model from view as part of initialization. When true, the toggle switch value will be 
	//		added to the model attributes as part of initialization. (Passed to child views.)
	//	@option form_trackchanges (bool, default=true): Controls whether the view should track changes
	//		to the underlying HTML widget. When true, on an onchange event, the appropriate model 
	//		attribute will be updated.
	
	//	@option calendar_fieldnames: Field names to be used to instantiate calendar UI widget
	
	//	@option calendar_widget_container_selector (str, default='.datepicker'):
	//		Selector string used to locate and initialize jQuery UI widgets

	//	@signal 'calendar:view:init' fieldname (str), calendar view (GuruLabs.Views.CalendarWidgetView):
	//		Triggered when a calendar view is initialized

	init_calendar_fields: true,

	calendar_widget_container_selector: GuruLabs.calendar_widget_selector,

	form_loaddata: true,	// Whether data should be loaded from child views
	form_trackchanges: true, //	Whether the view should track changes to calendar input

	calendar_fieldnames: [],

	initialize: function(options) {
		options = options || {};
		_.defaults(options, {
			calendar_widget_container_selector: this.calendar_widget_container_selector,
			init_calendar_fields: this.init_calendar_fields,
			calendar_fieldnames: this.calendar_fieldnames,
		});
		this.calendar_widget_container_selector = options.calendar_widget_container_selector;
		this.init_calendar_fields = options.init_calendar_fields;
		this.calendar_fieldnames = options.calendar_fieldnames;

		// Initialize calendar widgets
		if (this.init_calendar_fields) this.initView();
	}, 

	initView: function() {
		// Initialize UI references and Calendar fields
		_.each(this.calendar_fieldnames, this.initCalendarView.bind(this));
	}, 

	initCalendarView: function(fieldname) {
		// Initialize calendar widget view for field
		var calendarwidget_container = this.$('[name='+fieldname+']');
		// Ensure that manager found a valid container
		if (calendarwidget_container.length > 0) {
			var calendarwidget_view = new GuruLabs.Views.CalendarWidgetView({
				fieldname: fieldname,
				model: this.model,
				el: calendarwidget_container,
				form_loaddata: this.form_loaddata,
				form_trackchanges: this.form_trackchanges,
			});
			// Trigger init signal for manager view
			this.trigger('calendar:view:init', fieldname, calendarwidget_view);
		}
	}

});


GuruLabs.Views.CalendarWidgetView = GuruLabs.Views.BaseView.extend({
	//	Calendar Widget: Initializes a jQuery UI datepicker and translates updates for
	//	a Backbone.js model.

	//	@option init_calendar (bool, default=true): Toggles whether initView should be called
	//		as part of the view's first initialization. When false, initView must be called manually.

	//	@option form_loaddata (bool, default=true): Controls whether data should be added to the model
	//		as part of initializing the view.
	//	@option form_trackchanges (bool, default=true): Controls whether the view should track changes
	//		to the underlying HTMl widget. When true, on an onchange event, the appropriate model
	//		attribute will be updated

	//	@option show_animation (str, default='slideDown'): Animation which should be shown when
	//		opening and closing the jQuery UI datepicker dialog
	//	@option show_months (int, default=1): Number of months to be shown in the date picker
	//	@option date_format (str, default='M d, yy' -> "Oct 15, 2014"): The date string format that should be
	//		used in the text input component of the date picker and passed to view callbacks
	//	@option first_day (int, default=1, options=[0, 1]): The first day of the week. Valid options include
	//		0 (Sunday), or 1 (Monday).

	//	@signal 'calendar:select' cdate (Date), datetext (str):
	//		Signal fired when a date/time is selected for the widget managed by the view.
	//		The first argument of callback methods is the selected value (converted to Date/Time),
	//		while the second is the selected value string.
	//	@signal 'calendar:hide'	 cdate (Date), datetext (str):
	//		Signal fired when the calendar selection widget is hidden. The first argument of the
	//		callback method is the selected value (converted to Date/Time),
	//		while the second is the selected value string.

	fieldname: undefined,		// Model field name
	form_loaddata: true, 		// Whether the data values should be loaded form the form
	form_trackchanges: true,	// Whether the view should track changes to the date picker

	init_calendar: true,

	show_animation: 'slideDown',		// Animation to show when opening/closing the date picker
	show_months: 1,			// Number of months to show in the date picker
	date_format: 'M d, yy',		// Date string format
	first_day: 1,			// First day of the week

	initialize: function(options) {
		options = options || {};
		var cview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'form_loaddata', 'form_trackchanges', 'init_calendar', 
				'show_animation', 'show_months', 'date_format', 'first_day')));
		this.fieldname = options.fieldname;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.init_calendar = options.init_calendar;
		this.show_animation = options.show_animation;
		this.show_months = options.show_months;
		this.date_format = options.date_format;
		this.first_day = options.first_day;

		// View events
		this.listenTo(this, 'calendar:select', this.updateModelProperty.bind(this));

		if (this.init_calendar) this.initView();
	},

	initView: function() {
		// Initialize jQuery UI datepicker and view UI references
		var cview = this;
		this.$el.datepicker({
			showAnim: this.show_animation,
			numberOfMonths: this.show_months,
			dateFormat: this.date_format,
			firstDay: this.first_day,
			onSelect: function(datestr, calendarwidget) {
				cview.trigger('calendar:select', cview.$el.datepicker('getDate'), datestr);
			},
			onClose: function(datestr, calendarwidget) {
				cview.trigger('calendar:hide', cview.$el.datepicker('getDate'), datestr);
			}
		});
		// Ensure datepicker starts closed
		this.$el.datepicker('hide');
	},

	loadFormData: function() {
		//	Add the form data to the model associated with the view. Overwrites any existing value
		//	currently saved in the model.
		if (_.isUndefined(this.fieldname)) throw new Error('Fieldname for the view is not defined');
		this.model.attributes[this.fieldname] = this.$el.datepicker('getDate');
	},

	updateModelProperty: function(cdate) {
		// If track changes is enabled, update the model date
		if (this.form_trackchanges) this.model.set(this.fieldname, cdate);
	},

	setCalendarMaxDate: function(cdate) {
		// Set the maximum available date on the jQuery UI calendar
		this.$el.datepicker('option', 'maxDate', cdate);
	},

	setCalendarMinDate: function(cdate) {
		// Set the minimum available date on the jQuery UI calendar
		this.$el.datepicker('option', 'minDate', cdate);
	}
}); 