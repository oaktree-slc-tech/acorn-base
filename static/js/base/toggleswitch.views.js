// Backbone.js classes used for managing Guru Labs toggle switches
var GuruLabs = GuruLabs || {
	Models: {},
	Collections: {},
	Views: {}
}

GuruLabs.Views.ToggleSwitchManager = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchManager is used to initialize toggle switches

	odefaults: {},			// View default options

	form_loaddata: true,	// Whether the data should be loaded from the view
	form_trackchanges: true,	// Whether the view should track switch changes

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	initialize: function(options) {
		options = options || {};
		var mview = this;
		// View options
		_.defaults(options, _.extend(this.odefaults, 
			_.pick(this, 'form_loaddata', 'form_trackchanges', 'toggleswitch_fieldnames')));
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_fieldnames = options.toggleswitch_fieldnames;
		
	},

})