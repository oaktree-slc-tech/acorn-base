// Backbone.js models and collections classes which can be used to manage related model items
var BaseModel = Backbone.Model.extend({});

var BaseModelCollection = Backbone.Collection.extend({
	modelname: undefined,
	model: BaseModel,
	initialize: function(options) { this.modelname = options.modelname; }
});