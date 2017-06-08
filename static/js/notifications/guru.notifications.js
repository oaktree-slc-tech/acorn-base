// Guru Labs Notifications

// Requires: Guru Labs Base Models, Guru Labs Base Views

GuruLabs.Notifications = GuruLabs.Notifications || {};
GuruLabs.Notifications.api = _.extend(GuruLabs.Notifications.api || {}, {
	message_header: 'header',
	message_subhead: 'subheader',
	message_body: 'message',
	confirmation: 'confirmation',
	confirmation_button_text: 'confirmation-button-text',
	data: {
		default_selector: 'data'
	},
})

GuruLabs.Notifications.template_popup_notification = _.template('<% if (data.title) { %><h3 class="notification"><%- data.title %></h3><% } %><div><%- data.message %></div>', { variable: 'data' });
GuruLabs.Notifications.notification_types = { alert: 'alert', error: 'error', warning:'warning', success: 'success' }
GuruLabs.Notifications.options = {
	css_show_class: 'animated fadeIn',	//	CSS animation for showing the notification
	css_hide_class: 'animated fadeOut',	//	CSS animation for hiding the notification
	display_duration: 3000,
	hover_checkstate_duration: 500,
	jquery_show_method: 'fadeIn',	// jQuery method for showing the notifcation (fallback)
	jquery_hide_method: 'fadeOut',	// jQuery method for hiding the nofication (fallback)
	target: 'body',
	message_types: {
		error: 'toast-error',
		alert: 'toast-info',
		success: 'toast-success',
		warning: 'toast-warning',
	},
	icon_class: 'toast-info',
	position_class: 'toast-top-right',
	title_class: 'toast-title',
	toast_class: 'toast',
	container_element: 'header',
	container_id: 'toast-container',
	message_element: 'div',
	message_class: 'toast-message',
	message_hover_class: 'toast-persist',
	close_html: '<button type="button">&times;</button>'
}
GuruLabs.Notifications.$container = undefined;

GuruLabs.Notifications.createContainer = function(options) {
	//	Create a container element to which notifications will be added
	options = options || {};
	$container = $('<'+options.container_element+'/>')
		.attr('id', options.container_id)
		.addClass(GuruLabs.Notifications.options.position_class)
		.attr('aria-live', 'polite')
		.attr('role', 'alert');
	$container.appendTo($(options.target));
	return $container;
}

GuruLabs.Notifications.notify = function(el, options) {
	//	Display the notification element. Binds show, hide, and close event handlers.
	
	//	@input el (jQuery element reference): Element to show
	//	@input options (object): Options hash. Takes the same options as userNotification.
	//		See below for full descriptions.

	//	@callback before_open (function): Callback function invoked before the notification popup is displayed
	//	@callback open (function): Callback function invoked when the notification popup is displayed
	//	@callback close (function): Callback function invoked when the notification popup is closed

	//	@jquery-signal 'notification:close': Handler attached to the notification which can
	//		be used to close the notification and remove it from the DOM.
	//		Use: el.trigger('notification:close');
	//	@jquery-signal 'notification:hide': Handler attached to the notification which
	//		be used to hide the notification (after which it will be closed and removed).
	//		Use: el.trigger('notification:hide');

	// Mouse-over events
	var hover_menter = function(event) {
		event.preventDefault();
		el.addClass(GuruLabs.Notifications.options.message_hover_class);
	}
	var hover_mleave = function(event) {
		event.preventDefault();
		el.removeClass(GuruLabs.Notifications.options.message_hover_class);
	}

	// Close the notification and remove from DOM
	var closenotification = function() {
		// Close the notification, trigger callbacks

		// Trigger the close callback
		if (_.isFunction(options.close)) options.close(el);
		// Hide notification, trigger after_close (if defined), remove element
		el.hide(0, function(){
			if (_.isFunction(options.after_close)) options.after_close(el);
			el.remove();
		});
	}

	// Hide notification, trigger close
	var hidenotification = function() {
		if (Modernizr.cssanimations) {
			GuruLabs.css3Animation({
				el: el,
				animation_class: GuruLabs.Notifications.options.css_hide_class,
				after_animation: closenotification,
			});
		} else {
			// jQuery fallback
			el[GuruLabs.Notifications.options.jquery_hide_method]({ complete: showNotification });
		}
	}

	// Autohide notification
	var autohide = function() {
		if (!el.hasClass(GuruLabs.Notifications.options.message_hover_class)) hidenotification();
		else setTimeout(autohide, GuruLabs.Notifications.options.hover_checkstate_duration);
	}

	//	Show the notification
	var shownotification = function() {
		if (_.isFunction(options.open)) options.open(el);
		if (!options.persistent) setTimeout(autohide, options.duration);
	}

	// Attach notification event handlers
	el.on('notification:close', closenotification);
	el.on('notification:hide', hidenotification);
	el.hover(hover_menter, hover_mleave);

	// Add notification to container
	GuruLabs.Notifications.$container.append(el);

	// Hide notification before triggering animations
	el.hide();

	if (_.isFunction(options.before_open)) options.before_open(el);

	// Show animation
	if (Modernizr.cssanimations) {
		// CSS animations
		GuruLabs.css3Animation({
			el: el,
			animation_class: GuruLabs.Notifications.options.css_show_class,
			after_animation: shownotification,
		});
	} else {
		// jQuery fallback
		el[GuruLabs.Notifications.options.jquery_show_method]({ complete: shownotification });
	}
}


GuruLabs.initNotifications = function(options) {
	options = options || {};
	//	Initialize global options for Guru Labs notifications

	//	@option css_show_class (str, default='animated fadeIn'): Class string added to notification on show
	//	@option css_hide_class (str, default='animated fadeOut'): Class string added to noficiation on hide
	//	@option target (str, default='body'; or jQuery element reference): Selector string or jQuery element
	//		reference where the container element should be appended.
	//	@option icon_classes (object, 
	//		default: {error: 'toast-error', alert: 'toast-info', success: 'toast-success', warning: 'toast-warning'})
	//		Object which holds the classes that should be used for toast message notifications
	_.defaults(options, GuruLabs.Notifications.options);
	GuruLabs.Notifications.options = options;
	if (!GuruLabs.Notifications.$container) 
		GuruLabs.Notifications.$container = GuruLabs.Notifications.createContainer(options);

	console.log('Notifications initialize with options', options);
}


GuruLabs.userNotification = function(usermessage, options) {
	// 	Convenience function for displaying on-screen notifications.
	
	//	@input usermessage (str): Message to be displayed to the user

	//	@option title (str, default=undefined): Optional title that can be added to the notification context
	//	@option type (str, default='alert'): Type of notification which should be rendered. Valid types: 
	//		'alert', 'error', 'success', 'warning'
	
	//	@option el (jQuery element reference, default=undefined): jQuery element reference to which the 
	//		user message should be added.
	//	@option template (_.template, default=Gurulabs.template_popup_notification): Template used to render the
	//		notification message
	//	@option render (bool, default=true): When true, the message provided in usermessage will be compiled
	//		using the provided template and added to the element in options.el.

	//	@callback open (function): Callback function triggered after the notification has been shown.
	//		The callback will be passed the notification element (el) in the arguments.
	//	@callback close (function): Callback function triggered after the notification has been closed.
	//		The callback will be passed the notification (el) in the arguments.

	//	@returns jQuery element: notification element

	options = options || {};

	// Notification defaults
	_.defaults(options, {
		template: GuruLabs.Notifications.template_popup_notification,		// Template used to render notification
		type: GuruLabs.Notifications.notification_types.alert,
		persistent: false,
		duration: GuruLabs.Notifications.options.display_duration,
		tap_dismiss: true,
		render: true,
	});

	// Verify options
	if (!_.isFunction(options.template))
		throw new Error('userNotification: unable to display notification, no message template provided');
	if (!_.contains(_.keys(GuruLabs.Notifications.notification_types), options.type))
		throw new Error('userNotification: invalid message type '+options.type);

	// Initialize notifications if not already initialized
	if (!GuruLabs.Notifications.$container) GuruLabs.initNotifications()

	// Create notification elements
	var $toast = $('<'+GuruLabs.Notifications.options.message_element+'/>');
	var $message = $('<'+GuruLabs.Notifications.options.message_element+'/>');
	var $close = $('<'+GuruLabs.Notifications.options.message_element+'/>')

	// Apply notification classes (toast class and message type)
	$toast.addClass(GuruLabs.Notifications.options.toast_class).addClass(GuruLabs.Notifications.options.message_types[options.type]);
	$message.addClass(GuruLabs.Notifications.message_class);

	// Add event handlers
	if (options.tap_dismiss) {
		// Dismiss notification on click/tap
		$toast.on('click', function(event) {
			event.preventDefault();
			$toast.trigger('notification:hide');
		});
	}

	// Create user notification, append elements to containers
	var $usermessage = options.render && usermessage ? $(options.template({ 'title': options.title, 'message': usermessage, })) 
		: $('<'+GuruLabs.Notifications.options.message_element+'/>');
	
	// Append to options.el (if provided)
	if (options.el && options.el.length) $usermessage.appendTo(options.el);
	else options.el = $usermessage;
	options.el.appendTo($message);
	$message.appendTo($toast);

	GuruLabs.Notifications.notify($toast, options);

	return $toast;
}


GuruLabs.checkMessageStructure = function(msgdata, template) {
	// 	Verify that a user notification message has all of the 
	//	needed components in order to render correctly
	//	@input msgdata (JSON object): Message structure to be checked
	//	@input template (function): Template function to be verified
	if ((_.has(msgdata, GuruLabs.Notifications.api.message_header)) & (_.has(msgdata, GuruLabs.Notifications.api.message_body))) {
		// Notify user that there was an error processing the password
		if (_.isFunction(template)) return true;
	}
	return false;
}


GuruLabs.viewNotifications = function(view) {
	// Convenience function used for connection the notification:user and
	// notification:error signals to the GuruLabs.userNotification processor.
	// Uses the view's own listenTo method, which will release the resources upon
	// having "view.remove" called.

	// @input view: View which should be connected to the notification signals.
	view.listenTo(view, 'notification:user', GuruLabs.userNotification);
	view.listenTo(view, 'notification:error', GuruLabs.userNotification);
}


GuruLabs.template_button = _.template('<a class="button <% if (data.class) { print(data.class) } %>"><%- data.text %></a>', { variable: 'data' });
GuruLabs.button = function(options) {
	// Create a button

	//	@input options (object): Options hash

	//	@option text (str, required): Button text
	//	@option class (str): Class string to be added to the button
	//	@option click (function): Event handler function to be attached to the button click event

	//	@returns jQuery element: Button element with event handlers attached

	options = options || {};
	_.defaults(options, { template: GuruLabs.template_button, });
	if (!options.text) throw new Error('GuruLabs.button: Unable to create button, no button text provided');
	if (!_.isFunction(options.template)) throw new Error('GuruLabs.button: Invalid button template');
	if (!_.isFunction(options.click)) throw new Error('GuruLabs.button: Unable to create button, no click event handler provided');
	var $button = $(options.template(options));
	$button.on('click', options.click);
	return $button;
}