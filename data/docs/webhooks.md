# Webhook Event Delivery

When a task is created or modified, the service sends a webhook to the subscriber’s URL. The handler must return an HTTP 2xx status code within five seconds. If the request results in an error or times out, the service will retry up to three times. Use `event_id` to prevent a single event from being processed more than once.
