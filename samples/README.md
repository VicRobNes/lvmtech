# samples

`flight_record_ac992.png` is an image-based flight-record fixture for
Air Canada AC 992 (MEX → YYZ, Saturday, April 11). It replaces a previously
intended Expedia email-receipt PDF fixture with an image-style flight record
so the sample matches the visual format used downstream.

## Regenerate

```
pip install Pillow
python samples/flight_record_ac992.py
# or
make sample
```

Flight data lives at the top of `flight_record_ac992.py` — edit the
constants and re-run to produce a different record.
