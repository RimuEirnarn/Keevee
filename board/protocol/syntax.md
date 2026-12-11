# Keevee client-server syntax

## Request

```txt
request     = command, { whitespace, argument }, newline ;
command     = identifier ;
argument    = bare_argument | quoted_argument ;
identifier  = letter, { letter | digit | "_" } ;
```

## Response

A response starts with a one-character prefix. A response ends with a newline.

```txt
response = simple_string | error | integer | float | frame | map | bulk | null ;
newline  = "\r\n" ;
```

### Simple String (`+` prefix)

Use a simple string to return text without a type descriptor.

```txt
simple_string = "+", text, newline ;
text          = utf8_char, { utf8_char } ;
```

### Error (`-` prefix)

Use an error to return an error message.

```txt
generic_error = "-", text, newline ;
```

The receiver treats an error response as an exception.

### Integer (`:` prefix)

Use an integer to return a signed decimal integer.

```txt
integer_response = ":", decimal_integer, newline ;
decimal_integer  = [ "-" ], digit, { digit } ;
```

### Float (`#` prefix)

Use a float to return a decimal floating-point number.

```txt
float_response = "#", float_value, newline ;
```

### Frame (`*` prefix)

Use a frame to return a list of byte strings.

```txt
frame         = "*", length, newline, { frame_item } ;
frame_item    = "$", item_length, newline, byte_string ;
item_length   = digit, { digit } ;
length        = digit, { digit } ;
byte_string   = octet, { octet } ;
```

The `length` value defines the number of frame items.
Each `item_length` value defines the number of bytes in the related frame item.

### Map (`%` prefix)

Use a map to return an ordered set of named values.

```txt
map             = "%", descriptor_list, newline, { map_entry } ;
descriptor_list = map_descriptor, { ",", map_descriptor } ;
map_descriptor  = kind, ":", key_length, ":", value_length ;
kind            = "blob" | "string" | "integer" | "float" | "none" ;
key_length      = digit, { digit } ;
value_length    = digit, { digit } ;
map_entry       = map_key, map_value, newline ;
map_key         = utf8_char, { utf8_char } ;
map_value       = blob | string | integer | float | none ;
```

The order of the map descriptors has the same order as the map entries.
The `key_length` value defines the byte length of the key.
The `value_length` value defines the byte length of the value.
A `map_entry` starts with the key bytes and ends with the value bytes.
The key and value do not use a separate separator between them.

Each map value uses the type in the related map descriptor:

* `blob` returns bytes.
* `string` returns text.
* `integer` returns an integer.
* `float` returns a floating-point number.
* `none` returns no value.

### Typed Bulk (`$` prefix)

Use a typed bulk response to return one or more values with type and length information.

```txt
typed_bulk      = "$", descriptor_list, newline, [ typed_payload ], newline ;
descriptor_list = type_descriptor, { ",", type_descriptor } ;
typed_payload   = typed_value, { typed_value } ;
typed_value     = blob | string | integer | float | none ;

type_descriptor = kind, ":", length ;
kind            = "blob" | "string" | "integer" | "float" | "none" ;
length          = digit, { digit } | "-1" ;
blob            = byte_string ;
string          = utf8_char, { utf8_char } ;
integer         = decimal_integer ;
float           = float_value ;
none            = empty ;
```

Each descriptor value has the same position as each typed value.
For `blob`, `string`, `integer`, and `float`, `length` is the exact length of the value in bytes.
For `none`, use `length` with the value `0`.

When a typed bulk response contains one descriptor and one value, the receiver returns the value directly.
When a typed bulk response contains more than one descriptor, the receiver returns a list of values.

### Untyped Bulk (`$` prefix)

Use an untyped bulk response to return a list of names or strings.

```txt
untyped_bulk = "$", name, { ",", name }, newline ;
name         = utf8_char, { utf8_char } ;
```

The receiver returns a string for one name.
The receiver returns a list of strings for more than one name.

### Null (`_` prefix)

Use a null response to return no value.

```txt
null_response = "_", newline ;
```
