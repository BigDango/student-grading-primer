# Edge Case: Students without a mark

The API allows `mark` to be optional when creating a student. If the request does
not include `mark`, or if it is provided as `null` or an empty string, the
backend stores the student's mark as `None`.

This keeps the student record persistent without inventing a fake score such as
0. The `/stats` endpoint only includes integer marks in its calculations, so
students without a mark do not lower the average or affect the min/max values.

For invalid marks, such as text, booleans, or numbers outside the range 0-100,
the backend returns a 404 error response as required by the primer's simplified
error handling rule.
