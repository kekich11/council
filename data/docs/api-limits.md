# API Request Limits

The API service allows up to 60 requests per minute per API key. If the limit is exceeded, the server returns an HTTP 429 status code. Before retrying, check the Retry-After header. To retrieve tasks in bulk, use pagination and limit the number of concurrent requests.
