// Backbone.js model classes used with the Django admin

var AdminBaseModel = BaseModel.extend({
	createurl: undefined,
	updateurl: undefined,
	related: {},
	initialize: function(attributes, options) {
		options = options || {};
		// Default options
		_.defaults(options, {related: {}});
		this.createurl = options.createurl;
		this.updateurl = options.updateurl;
		this.related = options.related;
	},
	toJSON: function() {
		var mjson = Backbone.Model.prototype.toJSON.apply(this, arguments);
		_.each(this.related, function(rcollection, rname){
			mjson[rname] =  _.pluck(rcollection.filter(function(model){
				return model.get('id') !== undefined;
			}), 'id');
		});
		return mjson;
	},
	url: function() {
		console.log(this.createurl, this.updateurl);
		if (!_.isUndefined(this.createurl)) return this.createurl;
		else if (!_.isUndefined(this.updateurl)) return this.updateurl
	},
});

var AdminBaseCollection = BaseModelCollection.extend({
	model: AdminBaseModel,
});