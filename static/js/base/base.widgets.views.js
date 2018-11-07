// Backbone.js classes used for managing Guru Labs jQuery UI widgets
GuruLabs.widgets = GuruLabs.widgets || {};
GuruLabs.widgets.api = _.extend(GuruLabs.widgets.api || {}, {
	searchurl: GuruLabs.api.searchurl,
	attr_model_fieldname: GuruLabs.api.attr_model_fieldname,
});

// Backbone.js classes used for managing Guru Labs toggle switches

// Global Variables and Data Structures - Toggle Switch
GuruLabs.toggleswitch_selector = '.guru-switch, .switch'


// Helper Methods
GuruLabs.toggleswitchFieldnames = function(mform, options) {
	// 	Return an array of fieldnames from a form.
	// 	@input mform (jQuery element reference): The form (or form fieldset) that should
	//		be searched for form elements. Only children of "mform" will be searched.
	//	@input toggleswitch_selector (default=GuruLabs.toggleswitch_selector):
	//		The selector string which should be used to search for toggle switch controls.
	//		By default, it will use the selector string defined in the global variable
	//		GuruLabs.toggleswitch_selector (the same value used to initialize the
	//		GuruLabs.Views.ToggleSwitchManager).
	options = options || {};
	_.defaults(options, {
		toggleswitch_selector: GuruLabs.toggleswitch_selector,
	});
	var fnames = [];
	if (_.isUndefined(mform)) throw new Error('Please provide a reference to a valid '
		+ 'jQuery form element');
	mform.find(options.toggleswitch_selector).each(function() {
		var mcontrol = $(this);
		var fname = mcontrol.find('input').first().attr('name');
		if (!_.isUndefined(fname)) fnames.push(fname);
	});
	return fnames;
}

GuruLabs.toggleSwitchType = function(container) {
	if (container.find('input[type=radio]').length > 0) return 'radio';
	else if (container.find('input[type=checkbox]').length > 0) return 'checkbox';
	else throw new Error('toggleSwitchType: Invalid checkbox widget target. This function may only be used '
		+ 'with radio group and checkbox based CSS toggle buttons.');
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
	//		the model attribute will be updated. (Passed to child views.)

	//	@option toggleswitch_template (_.template function, optional): Template function to be used for rendering
	//		the toggle switch HTML. (Passed to child views.)

	//	@option toggleswitch_boolean_value (bool, default=false): When true, the toggle switch view
	//		will convert the switch value to a boolean (true/false). When false, the switch value will be
	//		be used directly. (Passed to child views.)

	//	@signal 'toggleswitch:view:init' toggleswitch view (GuruLabs.Views.ToggleSwitchView):
	//		Triggered when a toggle switch view is initialized

	init_toggleswitch_fields: true,

	toggleswitch_container_selector: GuruLabs.toggleswitch_selector,	// Class name for toggle container

	form_loaddata: true,	// Whether the data should be loaded from child views
	form_trackchanges: true,	// Whether the view should track switch changes
	toggleswitch_boolean_value: false,

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	toggleswitch_template: undefined,

	initialize: function(options) {
		options = options || {};
		var mview = this;
		
		// View options
		_.defaults(options, _.extend({}, 
			_.pick(this, 'init_toggleswitch_fields', 'toggleswitch_fieldnames',
				'form_loaddata', 'form_trackchanges', 'toggleswitch_boolean_value')));
		this.init_toggleswitch_fields = options.init_toggleswitch_fields;
		this.toggleswitch_fieldnames = options.toggleswitch_fieldnames;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_boolean_value = options.toggleswitch_boolean_value;
		this.toggleswitch_template = options.toggleswitch_template;

		// Initialize view and toggleswitch fields
		if (this.init_toggleswitch_fields) this.initView();
	},

	initView: function() {
		// Initialize UI references and toggle switch fields
		_.each(this.toggleswitch_fieldnames, this.initToggleSwitch.bind(this));
	},

	initToggleSwitch: function(fieldname) {
		// Toggle switch container
		var taskswitch_control = this.$('[name='+fieldname+']');
		var taskswitch_container = taskswitch_control.parents(this.toggleswitch_container_selector);
		if (taskswitch_container.length > 0) {
			var toggleswitch_view = new GuruLabs.Views.ToggleSwitchView({
				fieldname: fieldname,
				model_fieldname: taskswitch_container.attr(GuruLabs.widgets.api.attr_model_fieldname)
					|| taskswitch_control.attr(GuruLabs.widgets.api.attr_model_fieldname),
				model: this.model,
				el: taskswitch_container,
				form_loaddata: this.form_loaddata,
				form_trackchanges: this.form_trackchanges,
				toggleswitch_boolean_value: this.toggleswitch_boolean_value,
				template: this.toggleswitch_template,
			});
			this.trigger('toggleswitch:view:init', toggleswitch_view);
		}
	},

});


GuruLabs.Views.ToggleSwitchView = GuruLabs.Views.BaseView.extend({
	// 	ToggleSwitchView: Used to track changes in Guru Labs toggle switches. The toggle switch view
	//	may be used with either a radio toggle switch (Guru Labs style switches) or with a checkbox style
	//	switch.

	//	@option fieldname (str, required): HTML field name for the widget
	//	@option model_fieldname (str, default=options.fieldname): Fieldname which should be used to update
	//		the model instance. If not included, defaults to the fieldname option.

	//	@property init_toggleswitch (bool, default=true): Toggles whether initView should be called as part
	//		of the view's first initialization. When false, initView must be called manually.

	//	@option toggleswitch_boolean_value (bool, default=false): When true, the toggle switch view
	//		will convert the switch value to a boolean (true/false). When false, the switch value will be
	//		be used directly.

	//	@option template (_.function, optional): Template which can be used to render the view HTML

	//	@property button_type (str, 'checkbox' or 'radio'): The type of input managed by the view. Set durin
	//		initView to either 'checkbox' or 'radio'.

	fieldname: undefined,			// View/model field name
	model_fieldname: undefined,		// Model field name, defaults to fieldname if none provided

	form_loaddata: true,			// Whether data values should be loaded form the form
	form_trackchanges: true,		// Whether the view should track switch changes

	init_toggleswitch: true,		// Toggles whether the toggle switch should be initialized as part of view init
	toggleswitch_boolean_value: false,	// Toggles whether the switch value should be converted to boolean

	button_type: undefined,			// Type of input: checkbox or radio button

	initialize: function(options) {
		options = options || {};
		var mview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'init_toggleswitch' , 'form_loaddata', 'form_trackchanges', 'toggleswitch_boolean_value')));
		this.fieldname = options.fieldname;
		this.model_fieldname = options.model_fieldname || options.fieldname;
		this.init_toggleswitch = options.init_toggleswitch;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_boolean_value = options.toggleswitch_boolean_value;
		this.template = options.template;

		// View signals
		this.listenTo(this.model, 'change:'+this.model_fieldname, this.updateSwitchValue.bind(this));

		if (this.init_toggleswitch) this.initView();
	},

	initView: function() {
		// 	Initialize the view
		//	1. Determine the type of switch
		//	2. Load form data (if form_loadata=true)
		//	3. Enable track changes (if form_trackchanges=true)

		// Initialize view and determine type of switch
		this.button_type = GuruLabs.toggleSwitchType(this.$el);

		// Load form data and endable track changes
		if (this.form_loaddata) this.loadFormData();
	},

	events: {
		'change input[type=radio]' : 'updateModelProperty',
		'change input[type=checkbox]' : 'updateModelProperty',
	},

	loadFormData: function() {
		if (_.isUndefined(this.model_fieldname)) throw new Error('Fieldname for the view is not defined');
		var dataval;
		if (this.button_type == 'radio') {
			// Set value for radio box button
			dataval = this.$('input[type=radio]:checked').val();
		} else if (this.button_type == 'checkbox') {
			// Set value for checkbox button
			dataval = this.$('input[type=checkbox]').is(':checked');
		}
		if (this.toggleswitch_boolean_value) dataval = GuruLabs.str2bool(dataval);
		this.model.attributes[this.model_fieldname] = dataval;
	},

	updateModelProperty: function(event) {
		if (this.form_trackchanges) {
			var control = $(event.target);
			var dataval;
			if (this.button_type == 'radio') dataval = control.val();
			else if (this.button_type == 'checkbox') dataval = control.is(':checked');
			if (this.toggleswitch_boolean_value) dataval = GuruLabs.str2bool(dataval);
			this.model.set(this.model_fieldname, dataval);
		}
	},

	updateSwitchValue: function() {
		if (this.form_trackchanges) {
			if (this.button_type == 'radio')
				// Set value of the radio button
				this.$('input[name="'+this.fieldname+'"][value="'+this.model.get(this.model_fieldname)+'"]')
					.prop('checked', true);
			//	Set the value of a checkbox
			else if (this.button_type == 'checkbox') this.$('input[type=checkbox]')
				.prop('checked', GuruLabs.str2bool(this.model.get(this.model_fieldname)));
		}
	}

});



// Backbone.js classes used for managing jQuery UI autocomplete search fields
GuruLabs.autocomplete_selector = '.autocomplete-search'

GuruLabs.Collections.AutocompleteValueCollection = GuruLabs.Collections.BaseModelCollection.extend({
	model: GuruLabs.Models.BaseModel,
	json_output_type: 'id',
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

	//	@option template_searchitem (_.template function or hash of template functions, required): Template used for 
	//		rendering autocomplete search results. If a hash of template functions is provided, they should be keyed to
	//		field's model name.
	//	@option template_fieldvalue_item (_.template function or hash of template functions, optional): Template used for rendering autocomplete
	//		field values. If a hash of template functions is provided they should be keyed to the field's model name.
 
	//	@option emptylist_selector (str or hash of selector strings, optional): Selector string used for locating the 
	//		emptylist control. (Passed to child views.)

	// @option autocomplete_minLength (int, default=2): Minimum number of characters a user must type before search is triggered
	// @option autocomplete_maxLength (int, default=5):	Maximum number of characters a user will type before search is triggered

	//	@option form_loaddata (bool, default=true): Controls whether data should be added to the model from the 
	//		view as part of initialization. (Passed to child views.)

	// @option fieldvalue_searchresult_allfields (bool, default=false): Toggles whether all search result fields should
	//		be used for initializing field value models. (Passed to child models.)
	//	@option fieldvalue_model (model class or hash of model classes, default=GuruLabs.Models.BaseModel): 
	//		Field value model class to be used for storing search result data. If a hash of model classes is 
	//		provided, they should be keyed to the field's model name.

	//	@option fieldvalue_selectors (hash of fieldvalue_selector objects -- see description below for more detail,
	//		default=undefined): The fieldvalue_selectors should be keyed to the model's field name. Passed to child views.

	//	@signal 'autocomplete:view:init' autocomplete manager view (GuruLabs.Views.AutocompleteSearchManager):
	//		Triggered when an autocomplete manager view is initialized

	init_autocomplete_fields: true,

	form_loaddata: false,

	autocomplete_container_selector: GuruLabs.autocomplete_selector, // Class name for autocomplete widget container
	autocomplete_control_selector: GuruLabs.autocomplete_selector, // Class name for the autocomplete input widget

	autocomplete_fieldnames: [],	// Fieldnames used to instantiate autosearch widgets

	autocomplete_minLength: 2,
	autocomplete_maxLength: 5,

	template_searchitem: undefined,
	template_fieldvalue_item: undefined,
	fieldvalue_model: GuruLabs.Models.BaseModel,

	fieldvalue_searchresult_allfields: false,	
	fieldvalue_selectors: undefined,

	emptylist_selector: undefined,

	initialize: function(options) {
		options = options || {};
		var autofieldmanager = this;

		// Autocomplete manager options
		_.defaults(options, _.extend({}, 
			_.pick(autofieldmanager, 'init_autocomplete_fields', 'form_loaddata',
				'autocomplete_fieldnames', 'autocomplete_container_selector',
				'autocomplete_minLength', 'autocomplete_maxLength',
				'autocomplete_control_selector', 'fieldvalue_searchresult_allfields', 
				'emptylist_selector', 'fieldvalue_model', 'fieldvalue_selectors')));
		this.init_autocomplete_fields = options.init_autocomplete_fields;
		this.form_loaddata = options.form_loaddata;
		this.autocomplete_fieldnames = options.autocomplete_fieldnames || []; // Autocomplete fields
		this.template_searchitem = options.template_searchitem; // Autocomplete search result item template 
		this.template_fieldvalue_item = options.template_fieldvalue_item; // Autocomplete field value item template
		this.autocomplete_container_selector = options.autocomplete_container_selector;
		this.autocomplete_control_selector = options.autocomplete_control_selector;
		this.fieldvalue_searchresult_allfields = options.fieldvalue_searchresult_allfields;
		this.autocomplete_minLength = options.autocomplete_minLength;
		this.autocomplete_maxLength = options.autocomplete_maxLength;
		this.emptylist_selector = options.emptylist_selector;
		this.fieldvalue_model = options.fieldvalue_model;
		this.fieldvalue_selectors = options.fieldvalue_selectors;

		// Verify that all view components are available
		if (!_.isFunction(this.template_searchitem) && !_.isObject(this.template_searchitem)) {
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
		// Initialize the autocomplete search manager

		// Reference to autocomplete widget container
		var autocomplete_control = this.$('[name='+fieldname+']');
		var autocomplete_container = autocomplete_control.parents(this.autocomplete_container_selector);
		if (autocomplete_container.length > 0) {

			// Retrieve the model fieldname
			var model_fieldname = autocomplete_control.attr(GuruLabs.widgets.api.attr_model_fieldname) || fieldname;

			// Retrieve the related items collection
			var related_items_collection = this.model.related[model_fieldname] 

			// If no related items collection defined in the model, create a new blank one
			if (!related_items_collection) {
				related_items_collection = new GuruLabs.Collections.AutocompleteValueCollection([], {
					modelname: model_fieldname,
				});
				this.model.addRelatedCollection(model_fieldname, related_items_collection)
			}

			// Ensure that the json_output_type of the related_items_collection is set to 'id'
			if (related_items_collection.json_output_type != 
				GuruLabs.Collections.AutocompleteValueCollection.prototype.json_output_type)
				related_items_collection.json_output_type = GuruLabs.Collections.AutocompleteValueCollection.prototype.json_output_type;

			// Ensure that the template search item and template field value for the model fields are functions
			var template_searchitem = this.template_searchitem;
			if (!_.isFunction(this.template_searchitem)) {
				template_searchitem = this.template_searchitem[model_fieldname];
				// Throw error if the search item template is not available (required view component)
				if (!_.isFunction(template_searchitem)) 
					throw new Error('Unable to initialize the search manager for ' + model_fieldname 
						+ '. No search item template available.')
			}
			var template_fieldvalue_item = this.template_fieldvalue_item;
			if (!_.isFunction(this.template_fieldvalue_item) && _.isObject(this.template_fieldvalue_item)) {
				// Retrieve the field value component from the object hash, if there is not template defined
				// fallback to a default, if no default, then set value as undefined (optional view component)
				template_fieldvalue_item = this.template_fieldvalue_item[model_fieldname];
				if (!template_fieldvalue_item) template_fieldvalue_item = this.template_fieldvalue_item.default;
			}

			// Autocomplete Search Field Value Model
			var fieldvalue_model = this.fieldvalue_model;
			if (_.isObject(this.fieldvalue_model) && this.fieldvalue_model[model_fieldname]) {
				fieldvalue_model = this.fieldvalue_model[model_fieldname];
			}
			var searchresult_value_attribute = (fieldvalue_model || {}).prototype.idAttribute;

			// Retrieve any field value selector strings associated with the field
			var fieldvalue_selectors = this.fieldvalue_selectors[model_fieldname];
			
			// Initialize autocomplete search manager
			var autocomplete_search_view = new GuruLabs.Views.AutocompleteSearchManager({
				fieldname: fieldname,
				model_fieldname: model_fieldname,
				collection: related_items_collection,
				model: this.model,
				el: autocomplete_container,
				searchurl: autocomplete_control.attr(GuruLabs.widgets.api.searchurl),
				form_loaddata: this.form_loaddata,
				render_fieldvalue_items_template: 
					_.isFunction(this.template_fieldvalue_item) || _.isObject(this.template_fieldvalue_item),
				template_searchitem: template_searchitem,
				template_fieldvalue_item: template_fieldvalue_item,
				fieldvalue_searchresult_allfields: this.fieldvalue_searchresult_allfields,
				autocomplete_minLength: this.autocomplete_minLength,
				autocomplete_maxLength: this.autocomplete_maxLength,
				emptylist_selector: _.isObject(this.emptylist_selector) ? 
					this.emptylist_selector[model_fieldname] : this.emptylist_selector,	
				fieldvalue_model: fieldvalue_model,
				fieldvalue_selectors: fieldvalue_selectors,
				searchresult_value_attribute: searchresult_value_attribute,
			});
			// Listen for signals for child views
			this.listenTo(autocomplete_search_view, 'notification:error', this.errorMessage.bind(this));
			this.trigger('autocomplete:view:init', autocomplete_search_view);
		}

	},

});


GuruLabs.autocompleteViewSearchSourceFunction = function(searchview, options) {
	// Compile an autocomplete `source` function compatible with GuruLabs autocomplete
	// search views

	// 	@option url (str or function): URL to which the request should be sent. May either be a URL string
	//		or a callable function. If a callable function, it should accept an input, the term entered
	//		into the autocomplete widget.
	
	//	@option serialize_data (function, default=JSON.stringify(term), required): Function used
	//		to serialize the search term prior to sending it to the server. Sinature:
	//		@input term (object): Search term as taken from the autocomplete search widget
	//		@returns str
	//	@option parse_results (function, default=return data.results, required): Optional function which 
	//		can be used to sanitize search results before passing them for rendering
	//		@input data (object): Response from the server
	//		@returns array of JSON objects: Desired search results ready for rendering
	
	//	@option signalname (str, default='autocomplete:search'): Signalname to be used for the response and results
	//		signal (see below for more details)
	
	//	@option signal_response (bool, default=true): Trigger a signal with the full server response. The signal
	//		includes both the sever response data and the autocomplete response function.
	//	@option signal_results (bool, default=true): Trigger a signal with the server results (parsed via parse_results)
	//	@option autocomplete_response (bool, default=true): Pass the results to the autocomplete search widget
	//		for display. When true, the autocomplete response function will be called with the results
	//		returned from options.parse_results. (See above for more detail.)

	//	@option search_minLength (int, default=0): Requires that the search term be at least the minimum specified
	//		length in order to trigger a data exchange with the server.
	//	@option signal_empty_search (bool, default=false): Trigger a signal if the search term is empty.

	//	@signal {{ signalname }}:response `data` (object): Signal emitted from view when a response is successfully
	//		returned from the server. The data object contains the JSON serialized version of the server
	//		response without any parsing.
	//	@ignal {{ signalname }}:results `results` (array of objects): Signal emitted from view when a response is
	//		successfully returned from the server and the results have been parsed. The results object
	//		contains the results after having been parsed by parse_results.
	//	@signal {{ signalname }}:search:empty: Signal emitted from view when an empty search term is passed
	//		to the source function. (Only enabled when options.signal_empty_search is true.)

	options = options || {};
	_.defaults(options, {
		serialize_data: function(term) { return JSON.stringify(term) },
		parse_results: function(data) { return data.results },
		signalname: 'autocomplete:search',
		signal_response: true,
		signal_results: true,
		autocomplete_response: true,
		search_minLength: 0,
		signal_empty_search: false,
	});

	// Validate required components of the callback
	if (!searchview) throw new Error('Unable to create source function, no source view provided');
	if (!options.url) throw new Error('Unable to create source function, invalid search URL, ', options.url);
	if (!_.isFunction(options.serialize_data)) 
		throw new Error('Unable to create source function, serialize_data is not a callable function')
	if (!_.isFunction(options.parse_results))
		throw new Error('Unable to create source function, parse_results is not a callable function');

	// Compile Autocomplete source function
	return function(term, response) {
		// 	@input term: search term from autocopmlete widget
		// 	@input response (function): response function from autocomplete function, invoked
		//		when options.autocomplete_response is true.
		term = term || { term: '' };

		// Trigger signal if the search from the autocomplete widget is empty
		if (options.signal_empty_search && term.term.length == 0)
			searchview.trigger(options.signalname+':empty');

		// Trigger search if the search term is longer than the specified minimum length
		if (term.term.length >= options.search_minLength) {

			GuruLabs.postJSON({
				url: _.isFunction(options.url) ? options.url(term) : options.url,
				data: options.serialize_data(term),
				success: function(data) {
					
					// Trigger response signal
					if (options.signal_response)
						searchview.trigger(options.signalname+':response', data, response);

					// Parse results, trigger results signal
					var sresults = options.parse_results(data);
					if (options.signal_results)
						searchview.trigger(options.signalname+':results', sresults);
					
					// Pass results to autocomplete response function
					if (options.autocomplete_response) response(sresults);
				}
			});

		}
	}
}


GuruLabs.Views.AutocompleteMixin = {
	// View mixin which can be used to autocomplete properties and methods to a view

	// @option autocomplete_minLength (int, default=2): Minimum number of characters a user must type before search is triggered
	// @option autocomplete_maxLength (int, default=5):	Maximum number of characters a user will type before search is triggered

	// Autocomplete options: number of characters a user must type before the search is performed
	autocomplete_minLength: 2,	// Minimum number of characters a user must type before search is triggered
	autocomplete_maxLength: 5,	// Maximum number of characters a user will type before search is triggered

	// UI References
	autocomplete_selector: GuruLabs.autocomplete_selector, // Class name for autocomplete input widget
	$autocomplete_control: undefined, // Autocomplete input widget

	initAutocompleteOptions: function(options) {
		options = options || {};
		_.defaults(options, _.extend({},
			_.pick(this, 'autocomplete_selector', 'autocomplete_minLength', 'autocomplete_maxLength')));

		this.autocomplete_selector = options.autocomplete_selector;
		this.autocomplete_minLength = options.autocomplete_minLength;
		this.autocomplete_maxLength = options.autocomplete_maxLength;
	},

	initViewAutocomplete: function() {
		// Initialize autocomplete components for the view
		this.$autocomplete_control = this.$(this.autocomplete_selector);
	},

	initAutocompleteWidget: function() {
		throw new Error('Autocomplete widget initialization must be implemented in view subclasses.');
	},

	search: function(options) {
		// Sends search text to the server (triggers 'search' method on Autocomplete jQuery UI widget)
		//	@option method (str, default='search'): Autocomplete jQuery UI method name
		//	@option value (str, default=text of autocomplete control): Search text to be sent to server
		options = options || {};
		_.defaults(options, {
			method: 'search',
			value: this.$autocomplete_control.val() || '',
		});
		this.$autocomplete_control.autocomplete(options.method, options.value)
	},
}


GuruLabs.Views.AutocompleteSearchManager = GuruLabs.Views.BaseView.extend({
	// Autocomplete search manager: Used to remotely query remote values and add
	// the results to a model related items collection

	//	@option fieldname (str, required): HTML field name for the widget
	//	@option model_fieldname (str, default=options.fieldname): Fieldname which should be used to update
	//		the model instance. If not included, defaults to the fieldname option.

	//	@option collection (GuruLabs.Collections.BaseModelCollection, required):
	//		Collection to which field value models should be added.

	//	@option init_autocomplete (bool, default=true): Toggles whether initView should be called
	//		as part of the view's first initialization. When false, initView must be called manually.

	//	@option form_loaddata (bool, default=false): Controls whether data should be added to the model
	//		from view as part of the initialization. When true, the autocopmlete search field value
	//		will be added to the collection as a new model. (Passed to child views.)

	//	@option render_fieldvalue_items_template (bool, deafult=false): Toggles whether the autocomplete search
	//		manager should render field value results using a microtemplate function or a blank element.
	//		When true, a microtemplate function will be used (should be passed as template_fieldvalue_item
	//		during view initialization). When false, the view will search for an empty new item to clone and use.

	// @option fieldvalue_searchresult_allfields (bool, default=false): Toggles whether all search result fields should
	//		be used for initializing field value models

	// @option autocomplete_source (function, default=GuruLabs.autocompleteViewSearchSourceFunction generated function):
	//		Source function which should be used with the autocomplete widget

	// 	@option template_searchitem: (_.template function, required): Template used for rendering autocomplete
	//		search results
	//	@option template_fieldvalue_item (_.template function, optional): Template used for rendering autocomplete
	//		field values

	//	@option emptylist_selector (str): Selector string used to locate and initialize the empty list
	//		indicator for the view.

	//	@option searchresult_value_attribute (str, default='id'): Model attribute used for the model
	//		unique server identifier

	//	@property $emptylist (jQuery element): Reference to the empty list indicator for the view

	//	@signal 'autocomplete:search:result:select', result: Triggered when an autocomplete search result
	//		is selected from the list. First argument is the jQuery UI result object.
	//	@signal 'autocomplete:focus': Triggered when the autocomplete widget receives focus
	//	@signal 'autocomplete:collection:empty': Triggered when the autocomplete collection is empty.

	//	@option fieldvalue_selectors (hash of field value selector objects, default=undefined):
	//		Selector strings which  can be used to load additional data from the field value HTML.
	//		The value will be loaded from the .text property of the element selected by the string.
	//		Passed to child autocomplete field value views.

	fieldname: undefined,	// Field name for the widget
	model_fieldname: undefined, //	Field name to be used in model updates, defaults to fieldname if not provided

	init_autocomplete: true,	
	render_fieldvalue_items_template: false, 	// Toggles whether blank element or microtemplate should be used for field values

	fieldvalue_searchresult_allfields: false,	// Toggles whether all search result fields should be used for field value models

	form_loaddata: false,

	collection: undefined, // Related item collection where matching items should be added
	template_searchitem: undefined, // Template used to render search result items
	template_fieldvalue_item: undefined, // Template used to render field value items
	searchurl: undefined, // URL where search querries should be sent

	// UI Class Names
	autocomplete_results_selector: '.search-results', // Class name for search results list
	fieldvalue_list_selector: '.field-values', // Class name for the field values list
	fieldvalue_selector: '.field-value',	// Class name for individual field values
	fieldvalue_newitem_selector: '.new-value.empty-form', // Class name 
	fieldvalue_selectors: undefined, // Hash of selector strings to pass to field value views
	fieldvalue_data_attr: 'data-value',	// Element attribute used to specify the field value data

	// UI References
	$search_resultslist: undefined, // Autocomplete search results list
	$fieldvalue_list: undefined, // Related items list
	$fieldvalue_newitem: undefined, // Blank new field item template, added to the view collection

	// Autocomplete options
	autocomplete_source: undefined,

	// Error messages and templates
	errormessage_alreadyselected: '<%= value %> has already been selected',	// Default template to use for error messages
	errortemplate_alreadyselected: undefined, // User defined template to use for error messages

	$emptylist: undefined,
	emptylist_selector: undefined,

	searchresult_value_attribute: 'id',	// Attribute used to specify the id of the search result model

	fieldvalue_model: GuruLabs.Models.BaseModel,
	
	initialize: function(options) {
		options = options || {};
		_.defaults(options, _.extend({},
			_.pick(this, 'init_autocomplete', 'form_loaddata',
				'render_fieldvalue_items_template',
				'autocomplete_selector', 'autocomplete_results_selector',
				'autocomplete_minLength', 'autocomplete_maxLength', 'fieldvalue_model',
				'fieldvalue_list_selector', 'fieldvalue_selector', 'fieldvalue_newitem_selector',
				'fieldvalue_searchresult_allfields', 'emptylist_selector',
				'searchresult_value_attribute', 'fieldvalue_selectors', 'fieldvalue_data_attr')));

		// Search manager reference
		var searchmanager = this;

		// Search manager options
		this.searchurl = options.searchurl;
		this.collection = options.collection;
		this.template_searchitem = options.template_searchitem;
		this.template_fieldvalue_item = options.template_fieldvalue_item;
		this.errortemplate_alreadyselected = options.errortemplate_alreadyselected;
		this.fieldname = options.fieldname;
		this.model_fieldname = options.model_fieldname || options.fieldname;
		this.init_autocomplete = options.init_autocomplete;
		this.form_loaddata = options.form_loaddata;
		this.autocomplete_results_selector = options.autocomplete_results_selector;
		this.fieldvalue_model = options.fieldvalue_model;
		this.fieldvalue_list_selector = options.fieldvalue_list_selector;
		this.fieldvalue_selector = options.fieldvalue_selector;
		this.fieldvalue_newitem_selector = options.fieldvalue_newitem_selector;
		this.render_fieldvalue_items_template = options.render_fieldvalue_items_template;
		this.fieldvalue_searchresult_allfields = options.fieldvalue_searchresult_allfields;
		this.emptylist_selector = options.emptylist_selector;
		this.searchresult_value_attribute = options.searchresult_value_attribute;
		this.fieldvalue_selectors = options.fieldvalue_selectors;
		this.fieldvalue_data_attr = options.fieldvalue_data_attr;

		// Check for the search URL
		if (!this.searchurl)
			throw new Error('AutocompleteSearchManager: search URL not provided to view');

		this.initAutocompleteOptions(options);

		// Compile the default autocomplete_source function
		_.defaults(options, {
			autocomplete_source: GuruLabs.autocompleteViewSearchSourceFunction(this, { url: this.searchurl }),
		});
		this.autocomplete_source = options.autocomplete_source;

		// Compile default error templates
		if (!_.isFunction(this.errortemplate_alreadyselected))
			this.errortemplate_alreadyselected = _.template(this.errormessage_alreadyselected);

		// Verify view components - collection, required templates, rendering options
		if (!this.collection)
			throw new Error('AutocompleteSearchManager: view collection not defined');
		if (!_.isFunction(this.autocomplete_source))
			throw new Error('AutocompleteSearchManager: Unable to initialize, invalid autocomplete_source function');
		if (!_.isFunction(this.template_searchitem)) 
			throw new Error('AutocompleteSearchManager: template_searchitem is not a valid template function');
		if (this.render_fieldvalue_items_template) {
			if (!_.isFunction(this.template_fieldvalue_item))
				throw new Error('AutocompleteSearchManager: render_fieldvalue_items_template enabled, but '
					+ 'template_fieldvalue_item is not a valid template function');
		}

		// View signals
		this.listenTo(this, 'autocomplete:search:result:select', this.searchResultSelect.bind(this));
		this.listenTo(this.collection, 'add', this.initFieldValueView.bind(this));
		this.listenTo(this.collection, 'add', this.emptylistStatusMessage.bind(this));
		this.listenTo(this.collection, 'remove', this.emptylistStatusMessage.bind(this));

		this.listenTo(this.collection, 'remove', function(fmodel){ fmodel.retire(); });	// Retire field value models upon removal

		if (this.init_autocomplete) this.initView();

	},

	initView: function() {
		
		// Initialize view, create autocomplete search widget
		this.initAutocompleteWidget();

		if (this.form_loaddata) this.loadFormData();

	},

	loadFormData: function() {
		// Load field data from the view HTML (add existing fieldvalues to collection)
		var searchmanager = this;
		this.$(this.fieldvalue_selector).each(function(){
			var control = $(this);
			if (control.attr(searchmanager.fieldvalue_data_attr) != 'new') {
				// Create field value model and view
				var fieldresult_model = searchmanager.initFieldValueModel({});
				var fieldresult_view = searchmanager.initFieldValueView(fieldresult_model, {
						form_loaddata: true,
						render: false,
						append_fieldvalue_list: false,
						el: control,
					});
				// Initialize field value view
				fieldresult_view.initView();
				searchmanager.collection.add(fieldresult_model, {silent: true});
			}
		});
	},

	initFieldValueModel: function(searchresult, options) {
		// 	Create a field value item from a search result item. By default, creates an item
		//	which only includes the 'id', 'value', and 'description' fields from the search result
		//	@option all_fields (bool, default=false): Toggles whether the field model should be 
		//		initialized with only the id, value, and description fields of the result or 
		//		all fields.
		options = options || {};
		_.defaults(options, {all_fields: this.fieldvalue_searchresult_allfields });
		// Search result core data
		var searchresult_data;
		if (!options.all_fields) {
			searchresult_data = {
				value: searchresult.value,
				description: searchresult.description,
			}
			searchresult_data[this.searchresult_value_attribute] = searchresult[this.searchresult_value_attribute];
		} else { searchresult_data = searchresult; }
		return new this.fieldvalue_model(searchresult_data);
	},

	searchResultSelect: function(searchresult) {
		// 	Search results selected, check to see if value currently in collection, initialize new model
		//	if the result is not yet in the model
		if (_.isUndefined(this.collection.get(searchresult.id))) {
			// Create field value model
			var fieldvalue_model = this.initFieldValueModel(searchresult);
			this.collection.add(fieldvalue_model);
		}
	},

	initFieldValueView: function(fmodel, options) {
		// Initialize a field value view from a field value model
		//	@options form_loaddata (bool, default=false): Load field value data from field value view HTML
		//	@option render_append_fieldvalue_list (bool, default=true): When true, the method will 
		//		render field value model HTML and append the result to the field value list.

		options = options || {};
		_.defaults(options, {
			form_loaddata: false,
			render: true,
			append_fieldvalue_list: true
		});
		var viewoptions = { 
			model: fmodel, 
			data_attr: this.fieldvalue_data_attr
		}
		if (this.render_fieldvalue_items_template) {
			// Render child views via template
			_.extend(viewoptions, {
				template: this.template_fieldvalue_item,
				render_template: this.render_fieldvalue_items_template,
				form_loaddata: options.form_loaddata,
				el: options.el,
				value_attribute: this.searchresult_value_attribute,
				fieldvalue_selectors: this.fieldvalue_selectors,
			})
		} else {
			// Render child views via cloned element
			_.extend(viewoptions, {
				el: options.el || this.$fieldvalue_newitem.clone(),
				form_loaddata: options.form_loaddata,
				value_attribute: options.searchresult_value_attribute,
				fieldvalue_selectors: this.fieldvalue_selectors,
			});
		}

		// Render view
		if (options.render) {
			viewoptions.el = $(viewoptions.template(viewoptions.model.toJSON()));
		}
		// Initialize field value view
		var fieldvalue_view = new GuruLabs.Views.AutocompleteFieldValueView(viewoptions);
		
		// Append to the list view
		if (options.append_fieldvalue_list) fieldvalue_view.$el.appendTo(this.$fieldvalue_list);
		
		this.trigger('autocomplete:fieldvalue:view:init', fieldvalue_view);
		return fieldvalue_view;
	}, 

	renderFieldValueViews: function() {
		// Render the field value views for the models in the autocomplete manager collection
		var searchmanager = this;
		this.collection.forEach(function(fmodel){
			fmodel.trigger('view:destroy');
			searchmanager.initFieldValueView(fmodel);
		});
		this.emptylistStatusMessage();
	},

	emptylistStatusMessage: function() {
		if (this.collection.length == 0) this.trigger('autocomplete:collection:empty');
		if (this.$emptylist.length > 0) {
			if (this.collection.length) this.$emptylist.hide(); else this.$emptylist.show();
		}
	},

});
_.extend(GuruLabs.Views.AutocompleteSearchManager.prototype, GuruLabs.Views.AutocomleteMixin, {
	
	initAutocompleteWidget: function() {
		// Initialize autocomplete widget for search manager
		var searchmanager = this;

		// UI References
		this.initViewAutocomplete();
		this.$search_resultslist = this.$(this.autocomplete_results_selector);
		this.$fieldvalue_list = this.$(this.fieldvalue_list_selector);
		this.$fieldvalue_newitem = this.$(this.fieldvalue_newitem_selector);
		this.$emptylist = this.$(this.emptylist_selector);
		
		// Initialize jQuery autocomplete widget
		if (this.$autocomplete_control.length > 0) {
			this.$autocomplete_control.autocomplete({
			 	minLength: this.autocomplete_minLength,
				maxLength: this.autocomplete_maxLength,
				source: this.autocomplete_source,
				select: function(event, ui) {
					if (!_.isUndefined(searchmanager.collection)) {
						// Check to see if model exists in collection
						searchmanager.trigger('autocomplete:search:result:select', ui.item);
					}
					// Clear the autocomplete control value
					searchmanager.$autocomplete_control.val(''); return false;
				},
				appendTo: searchmanager.$search_resultslist,
			}).focus(function(){
				searchmanager.trigger('autocomplete:focus');
			}).data("ui-autocomplete")._renderItem = function( ul, item) {
				return $(searchmanager.template_searchitem(item)).prependTo(ul);
			};
		} else {
			throw new Error('Unable to initialize autocomplete control')
		}

		// Verify that the view initialized correctly (element init of field value views)
		if (!this.render_fieldvalue_items_template) {
			if (this.$fieldvalue_newitem.length == 0)
				throw new Error('AutocompleteSearchManager: Element rendering of field value '
					+ 'views enabled, but unable to locate the field value new item element.');
		}

		// Verify that view components exist
		if (this.$fieldvalue_list.length == 0)
			throw new Error('AutocompleteSearchManager: field value list is not defined');
	}
});


GuruLabs.Views.AutocompleteFieldValueView = GuruLabs.Views.BaseModelView.extend({
	// Autocomplete fieldvalue view : Used to manage (add/remove) field values to a fieldvalue list

	//	@option form_loaddata (bool, default=false): Controls whether data should be added to the model
	//		from view as part of the initialization. When true, the autocomplete field values will
	//		be obtained from the view HTML.
	//	@option render_template (bool, default=false): Toggles whether the autocomplete search
	//		manager should render field value results using a microtemplate function.
	//		When true, a microtemplate will be used (which should be passed as template during view
	//		initialization) to construct the view HTML.

	//	@option fieldvalue_selectors (hash of selector strings, keyed to field value model keyname,
	//		default={ label: '.data-label', description: .data-description }):
	//		Selector strings which can be used to load additional data from the field value HTML.
	//		The value will be loaded from the .text property of the element selected by the string.

	template: undefined,
	remove_fieldvalue_selector: '.field-remove',
	value_attribute: 'id',

	data_attr: 'data-value',

	form_loaddata: false,
	render_template: false,

	empty_form_class: 'new-value empty-form',

	fieldvalue_selectors: {
		'label' : '.data-label',
		'description' : '.data-description',
	},

	initialize: function(options) {
		options = options || {};
		
		// View options
		_.defaults(options, _.extend({}, 
			_.pick(this, 'remove_fieldvalue_selector', 'form_loaddata', 
				'render_template', 'value_attribute', 'fieldvalue_selectors', 'data_attr')));
		this.template = options.template;
		this.remove_fieldvalue_selector = options.remove_fieldvalue_selector;
		this.form_loaddata = options.form_loaddata;
		this.render_template = options.render_template;
		this.value_attribute = options.value_attribute;
		this.fieldvalue_selectors = options.fieldvalue_selectors;
		this.data_attr = options.data_attr;
		
		// Initialize base view
		GuruLabs.Views.BaseModelView.prototype.initialize.apply(this, [options,]);
		
		// Initialize events
		this.listenTo(this.model, 'view:destroy', this.remove.bind(this));	// Remove view immediately
		this.listenTo(this.model, 'destroy', this.removeView.bind(this));
	},

	events: {},

	render: function(options) {

		var fieldvalue_view = this;
		
		if (this.render_template) {
			// Render view from template
			GuruLabs.Views.BaseModelView.prototype.render.apply(this);
		} else {
			
			// Render/update field data for existing element
			this.updateViewFieldValueId();
			_.each(_.omit(this.model.toJSON(), 'id'), function(keyvalue, keyname){
				// Ensure that the selectors hash has the key name
				if (_.has(fieldvalue_view.fieldvalue_selectors, keyname)) {
					// Update the field with the appropriate value
					fieldvalue_view.updateFieldData(keyvalue, 
						fieldvalue_view.fieldvalue_selectors[keyname]);
				}
			});
			// Remove new fieldvalue classes
			this.$el.removeClass(this.empty_form_class);
		}
		
		// Initialize view UI
		this.initView();

		return this;
	},

	initView: function() {
		// Initialize form UI references, apply events hash, load form data
		this.events['click '+this.remove_fieldvalue_selector] = 'closeFieldValueView';
		this.delegateEvents(this.events);
		// Load form data
		if (this.form_loaddata) this.loadFormData();
	},

	loadFormData: function() {
		// Load field value data to associated model
		var fieldvalue_view = this;
		// Load filed value model id
		this.model.set(this.value_attribute, this.getFieldValueId());
		// Load field vaue associated data
		_.each(fieldvalue_view.fieldvalue_selectors, function(selector, keyname){
			fieldvalue_view.getFieldValue(keyname, selector);
		});
	},

	getFieldValueId: function() { return this.$el.attr(this.data_attr); },
	updateViewFieldValueId: function() { this.$el.attr(this.data_attr, this.model.get(this.value_attribute)); },
	getFieldValue: function(keyname, selector) {
		this.model.set(keyname, this.$(selector).text());
	},
	updateFieldData: function(fieldvalue, selector) { this.$(selector).text(fieldvalue); },

	closeFieldValueView: function(e) {
		e.preventDefault();
		if (!_.isUndefined(this.model)) this.model.retire();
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

	//	@signal 'calendar:view:init' calendar view (GuruLabs.Views.CalendarWidgetView):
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
			form_loaddata: this.form_loaddata,
			form_trackchanges: this.form_trackchanges,
		});
		this.calendar_widget_container_selector = options.calendar_widget_container_selector;
		this.init_calendar_fields = options.init_calendar_fields;
		this.calendar_fieldnames = options.calendar_fieldnames;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;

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
				model_fieldname: calendarwidget_container.attr(GuruLabs.widgets.api.attr_model_fieldname),
				model: this.model,
				el: calendarwidget_container,
				form_loaddata: this.form_loaddata,
				form_trackchanges: this.form_trackchanges,
			});
			// Trigger init signal for manager view
			this.trigger('calendar:view:init', calendarwidget_view);
		}
	}

});


GuruLabs.Views.CalendarWidgetView = GuruLabs.Views.BaseView.extend({
	//	Calendar Widget: Initializes a jQuery UI datepicker and translates updates for
	//	a Backbone.js model.

	//	@option fieldname (str, required): HTML field name for the widget
	//	@option model_fieldname (str, default=options.fieldname): Fieldname which should be used to update
	//		the model instance. If not included, defaults to the fieldname option.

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
		this.model_fieldname = options.model_fieldname || options.fieldname;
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
		
		// Load data from form (or populate the datepicker with the model value if one is available)
		if (this.form_loaddata) this.loadFormData();
		else if (this.model.get(this.model_fieldname)) {
			this.updateFieldData(this.model.get(this.model_fieldname));
		}
	},

	loadFormData: function() {
		//	Add the form data to the model associated with the view. Overwrites any existing value
		//	currently saved in the model.
		if (_.isUndefined(this.model_fieldname)) throw new Error('Model fieldname for the view is not defined');
		this.model.attributes[this.model_fieldname] = this.$el.datepicker('getDate');
	},

	updateModelProperty: function(cdate) {
		// If track changes is enabled, update the model date
		if (this.form_trackchanges) this.model.set(this.model_fieldname, cdate);
	},

	updateFieldData: function(fieldvalue) { this.$el.datepicker('setDate', fieldvalue); },

	setCalendarMaxDate: function(cdate) {
		// Set the maximum available date on the jQuery UI calendar
		this.$el.datepicker('option', 'maxDate', cdate);
	},

	setCalendarMinDate: function(cdate) {
		// Set the minimum available date on the jQuery UI calendar
		this.$el.datepicker('option', 'minDate', cdate);
	}
}); 