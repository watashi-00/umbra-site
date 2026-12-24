---
title: "5. The Auxiliary Library"
description: "The auxiliary library provides several convenient functions to interface C with Lua. While the basic API provides the primitive functions for all interactions between C and Lua,"
order: 5
---

The **auxiliary library** provides several convenient functions to interface C with Lua. While the basic API provides the primitive functions for all interactions between C and Lua, the auxiliary library provides higher-level functions for some common tasks.

All functions and types from the auxiliary library are defined in the header file `lauxlib.h` and have a prefix `luaL_`.

All functions in the auxiliary library are built on top of the basic API, and so they provide nothing that cannot be done with that API. Nevertheless, the use of the auxiliary library ensures more consistency to your code.

Several functions in the auxiliary library use internally some extra stack slots. When a function in the auxiliary library uses less than five slots, it does not check the stack size; it simply assumes that there are enough slots.

Several functions in the auxiliary library are used to check *C function* arguments. Because the error message is formatted for arguments (e.g., `bad argument #1`), you should not use these functions for other stack values.

Functions called `luaL_check*` always raise an error if the check is not satisfied.

## Functions and Types

Here we list all functions and types from the auxiliary library in alphabetical order.

### `void luaL_addchar (luaL_Buffer *B, char c);`

Adds the byte `c` to the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)).

### `const void luaL_addgsub (luaL_Buffer *B, const char *s, const char *p, const char *r);`

Adds a copy of the string `s` to the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)), replacing any occurrence of the string `p` with the string `r`.

### `void luaL_addlstring (luaL_Buffer *B, const char *s, size_t l);`

Adds the string pointed to by `s` with length `l` to the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). The string can contain *embedded zeros*.

### `void luaL_addsize (luaL_Buffer *B, size_t n);`

Adds to the buffer `B` a string of length `n` previously copied to the buffer area (see [§luaL_prepbuffer](/docs/auxiliary-library/#char-lual_prepbuffer-lual_buffer-b)).

### `void luaL_addstring (luaL_Buffer *B, const char *s);`

Adds the zero-terminated string pointed to by `s` to the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)).

### `void luaL_addvalue (luaL_Buffer *B);`

Adds the value on the top of the stack to the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). Pops the value.

This is the only function on string buffers that can (and must) be called with an extra element on the stack, which is the value to be added to the buffer.

### `void luaL_argcheck (lua_State *L, int cond, int arg, const char *extramsg);`

Checks whether `cond` is true. If it is not, raises an error with a standard message (see [`luaL_argerror`](/docs/auxiliary-library/#int-lual_argerror-lua_state-l-int-arg-const-char-extramsg)).

### `int luaL_argerror (lua_State *L, int arg, const char *extramsg);`

Raises an error reporting a problem with argument `arg` of the *C function* that called it, using a standard message that includes `extramsg` as a comment:

```lua
bad argument #<arg> to '<funcname>' (<extramsg>)
```

This function never returns.

### `void luaL_argexpected (lua_State *L, int cond, int arg, const char *tname);`

Checks whether `cond` is true. If it is not, raises an error about the type of the argument `arg` with a standard message (see [`luaL_typeerror`](/docs/auxiliary-library/#int-lual_typeerror-lua_state-l-int-arg-const-char-tname)).

### `typedef struct luaL_Buffer luaL_Buffer;`

Type for a **string buffer**.

A string buffer allows *C code* to build Lua strings piecemeal. Its pattern of use is as follows:

- First declare a variable `b` of type `luaL_Buffer`.

- Then initialize it with a call `luaL_buffinit(L,&b)`.

- Then add string pieces to the buffer calling any of the `luaL_add*` functions.

- Finish by calling `luaL_pushresult(&b)`. This call leaves the final string on the top of the stack.

If you know beforehand the maximum size of the resulting string, you can use the buffer like this:

- First declare a variable `b` of type `luaL_Buffer`.

- Then initialize it and preallocate a space of size `sz` with a call `luaL_buffinitsize(L,&b,sz)`.

- Then produce the string into that space.

- Finish by calling `luaL_pushresultsize(&b,sz)`, where `sz` is the total size of the resulting string copied into that space (which may be less than or equal to the preallocated size).

During its normal operation, a string buffer uses a variable number of stack slots. So, while using a buffer, you cannot assume that you know where the top of the stack is. You can use the stack between successive calls to buffer operations as long as that use is balanced; that is, when you call a buffer operation, the stack is at the same level it was immediately after the previous buffer operation. (The only exception to this rule is `luaL_addvalue`.) After calling `luaL_pushresult`, the stack is back to its level when the buffer was initialized, plus the final string on its top.

### `char *luaL_buffaddr (luaL_Buffer *B);`

Returns the address of the current content of buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). Note that any addition to the buffer may invalidate this address.

### `void luaL_buffinit (lua_State *L, luaL_Buffer *B);`

Initializes a buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). This function does not allocate any space; the buffer must be declared as a variable.

### `size_t luaL_bufflen (luaL_Buffer *B);`

Returns the length of the current content of buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)).

### `char *luaL_buffinitsize (lua_State *L, luaL_Buffer *B, size_t sz);`

Equivalent to the sequence `luaL_buffinit`, `luaL_prepbuffsize`.

### `void luaL_buffsub (luaL_Buffer *B, int n);`

Removes `n` bytes from the buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). The buffer must have at least that many bytes.

### `int luaL_callmeta (lua_State *L, int obj, const char *e);`

Calls a metamethod.

If the object at index `obj` has a metatable and this metatable has a field `e`, this function calls this field passing the object as its only argument. In this case this function returns true and pushes onto the stack the value returned by the call. If there is no metatable or no metamethod, this function returns false without pushing any value on the stack.

### `void luaL_checkany (lua_State *L, int arg);`

Checks whether the function has an argument of any type (including `nil`) at position `arg`.

### `lua_Integer luaL_checkinteger (lua_State *L, int arg);`

Checks whether the function argument `arg` is an integer (or can be converted to an integer) and returns this integer.

### `const char *luaL_checklstring (lua_State *L, int arg, size_t *l);`

Checks whether the function argument `arg` is a string and returns this string; if `l` is not `NULL` fills its referent with the string's length.

This function uses `lua_tolstring` to get its result, so all conversions and caveats of that function apply here.

### `lua_Number luaL_checknumber (lua_State *L, int arg);`

Checks whether the function argument `arg` is a number and returns this number converted to a `lua_Number`.

### `int luaL_checkoption (lua_State *L, int arg, const char *def, const char *const lst[]);`

Checks whether the function argument `arg` is a string and searches for this string in the array `lst` (which must be NULL-terminated). Returns the index in the array where the string was found. Raises an error if the argument is not a string or if the string cannot be found.

If `def` is not `NULL`, the function uses `def` as a default value when there is no argument `arg` or when this argument is `nil`.

This is a useful function for mapping strings to *C enums*. (The usual convention in Lua libraries is to use strings instead of numbers to select options.)

### `void luaL_checkstack (lua_State *L, int sz, const char *msg);`

Grows the stack size to `top + sz` elements, raising an error if the stack cannot grow to that size. `msg` is an additional text to go into the error message (or `NULL` for no additional text).

### `const char *luaL_checkstring (lua_State *L, int arg);`

Checks whether the function argument `arg` is a string and returns this string.

This function uses `lua_tolstring` to get its result, so all conversions and caveats of that function apply here.

### `void luaL_checktype (lua_State *L, int arg, int t);`

Checks whether the function argument `arg` has type `t`. See `lua_type` for the encoding of types for `t`.

### `void *luaL_checkudata (lua_State *L, int arg, const char *tname);`

Checks whether the function argument `arg` is a userdata of the type `tname` (see [§luaL_newmetatable](/docs/auxiliary-library/#int-lual_newmetatable-lua_state-l-const-char-tname)) and returns the userdata's memory-block address (see [§lua_touserdata](/docs/c-api/#void-lua_touserdata-lua_state-l-int-index)).

### `void luaL_checkversion (lua_State *L);`

Checks whether the code making the call and the Lua library being called are using the same version of Lua and the same numeric types.

### `int luaL_dofile (lua_State *L, const char *filename);`

Loads and runs the given file. It is defined as the following macro:

```lua
(luaL_loadfile(L, filename) || lua_pcall(L, 0, LUA_MULTRET, 0))
```

It *returns 0* (`LUA_OK`) if there are no errors, or 1 in case of errors. (Except for out-of-memory errors, which are raised.)

### `int luaL_dostring (lua_State *L, const char *str);`

Loads and runs the given string. It is defined as the following macro:

```lua
(luaL_loadstring(L, str) || lua_pcall(L, 0, LUA_MULTRET, 0))
```

It *returns 0* (`LUA_OK`) if there are no errors, or 1 in case of errors.

### `int luaL_error (lua_State *L, const char *fmt, ...);`

Raises an error. The error message format is given by `fmt` plus any extra arguments, following the same rules of `lua_pushfstring`. It also adds at the beginning of the message the file name and the line number where the error occurred, if this information is available.

This function never returns, but it is an idiom to use it in *C functions* as `return luaL_error(<args>)`.

### `int luaL_execresult (lua_State *L, int stat);`

This function produces the return values for process-related functions in the standard library (`os.execute` and `io.close`).

### `int luaL_fileresult (lua_State *L, int stat, const char *fname);`

This function produces the return values for file-related functions in the standard library (`io.open`, `os.rename`, `file:seek`, etc.).

### `int luaL_getmetafield (lua_State *L, int obj, const char *e);`

Pushes onto the stack the field `e` from the metatable of the object at index `obj` and returns the type of the pushed value. If the object does not have a metatable, or if the metatable does not have this field, pushes nothing and returns `LUA_TNIL`.

### `int luaL_getmetatable (lua_State *L, const char *tname);`

Pushes onto the stack the metatable associated with the name `tname` in the registry (see [§luaL_newmetatable](/docs/auxiliary-library/#int-lual_newmetatable-lua_state-l-const-char-tname)), or `nil` if there is no metatable associated with that name. Returns the type of the pushed value.

### `int luaL_getsubtable (lua_State *L, int idx, const char *fname);`

Ensures that the value `t[fname]`, where `t` is the value at stack index `idx`, is a table, and pushes that table onto the stack. Returns true if it finds a previous table there and false if it creates a new table.

Usage note: Beware the use of the return value of this function to conditionally initialize the new table. If the initialization raises an error, the table will not be properly initialized, but a subsequent execution of that code will detect that the subtable already exists and then skip the initialization.

### `const char *luaL_gsub (lua_State *L, const char *s, const char *p, const char *r);`

Creates a copy of string `s`, replacing any occurrence of the string `p` with the string `r`. Pushes the resulting string on the stack and returns it.

### `lua_Integer luaL_len (lua_State *L, int index);`

Returns the “length” of the value at the given index as a number; it is equivalent to the `#` operator in Lua (see [§len-op](/docs/the-language/#the-length-operator)). Raises an error if the result of the operation is not an integer. (This case can only happen through metamethods.)

### `int luaL_loadbuffer (lua_State *L, const char *buff, size_t sz, const char *name);`

Equivalent to `luaL_loadbufferx` with `mode` equal to `NULL`.

### `int luaL_loadbufferx (lua_State *L, const char *buff, size_t sz, const char *name, const char *mode);`

Loads a buffer as a Lua chunk. This function uses `lua_load` to load the chunk in the buffer pointed to by `buff` with size `sz`.

This function returns the same results as `lua_load`. `name` is the chunk name, used for debug information and error messages. The string `mode` works as in the function `lua_load`. In particular, this function supports mode `B` for fixed buffers.

### `int luaL_loadfile (lua_State *L, const char *filename);`

Equivalent to `luaL_loadfilex` with `mode` equal to `NULL`.

### `int luaL_loadfilex (lua_State *L, const char *filename, const char *mode);`

Loads a file as a Lua chunk. This function uses `lua_load` to load the chunk in the file named `filename`. If `filename` is `NULL`, then it loads from the standard input. The first line in the file is ignored if it starts with a `#`.

The string `mode` works as in the function `lua_load`.

This function returns the same results as `lua_load`, or `LUA_ERRFILE` for file-related errors.

As `lua_load`, this function only loads the chunk; it does not run it.

### `int luaL_loadstring (lua_State *L, const char *s);`

Loads a string as a Lua chunk. This function uses `lua_load` to load the chunk in the zero-terminated string `s`.

This function returns the same results as `lua_load`.

Also as `lua_load`, this function only loads the chunk; it does not run it.

### `unsigned int luaL_makeseed (lua_State *L);`

Returns a value with weak randomness. The parameter `L` can be `NULL` if there is no Lua state available.

### `void luaL_newlib (lua_State *L, const luaL_Reg l[]);`

Creates a new table and registers there the functions in the list `l`.

It is implemented as the following macro:

```lua
(luaL_newlibtable(L,l), luaL_setfuncs(L,l,0))
```

The array `l` must be the actual array, not a pointer to it.

### `void luaL_newlibtable (lua_State *L, const luaL_Reg l[]);`

Creates a new table with a size optimized to store all entries in the array `l` (but does not actually store them). It is intended to be used in conjunction with `luaL_setfuncs` (see [`luaL_newlib`](/docs/auxiliary-library/#void-lual_newlib-lua_state-l-const-lual_reg-l)).

It is implemented as a macro. The array `l` must be the actual array, not a pointer to it.

### `int luaL_newmetatable (lua_State *L, const char *tname);`

If the registry already has the key `tname`, returns 0. Otherwise, creates a new table to be used as a metatable for userdata, adds to this new table the pair `__name = tname`, adds to the registry the pair `[tname] = new table`, and returns 1.

In both cases, the function pushes onto the stack the final value associated with `tname` in the registry.

Usage note: Beware the use of the return value of this function to conditionally initialize the new metatable (e.g., by adding metamethods to it). If the initialization raises an error, the metatable will not be properly initialized, but a subsequent execution of that code will detect that the metatable already exists and then skip the initialization.

### `lua_State *luaL_newstate (void);`

Creates a new Lua state. It calls `lua_newstate` with `luaL_alloc` as the allocator function and the result of `luaL_makeseed(NULL)` as the seed, and then sets a warning function and a panic function (see [§C-error](/docs/c-api/#error-handling-in-c)) that print messages to the standard error output.

Returns the new state, or `NULL` if there is a *memory allocation error*.

### `T luaL_opt (L, func, arg, dflt);`

This macro is defined as follows:

```lua
(lua_isnoneornil(L,(arg)) ? (dflt) : func(L,(arg)))
```

In words, if the argument `arg` is nil or absent, the macro results in the default `dflt`. Otherwise, it results in the result of calling `func` with the state `L` and the argument index `arg` as arguments. Note that it evaluates the expression `dflt` only if needed.

### `lua_Integer luaL_optinteger (lua_State *L, int arg, lua_Integer d);`

If the function argument `arg` is an integer (or it is convertible to an integer), returns this integer. If this argument is absent or is `nil`, returns `d`. Otherwise, raises an error.

### `const char *luaL_optlstring (lua_State *L, int arg, const char *d, size_t *l);`

If the function argument `arg` is a string, returns this string. If this argument is absent or is `nil`, returns `d`. Otherwise, raises an error.

If `l` is not `NULL`, fills its referent with the result's length. If the result is `NULL` (only possible when returning `d` and `d == NULL`), its length is considered zero.

This function uses `lua_tolstring` to get its result, so all conversions and caveats of that function apply here.

### `lua_Number luaL_optnumber (lua_State *L, int arg, lua_Number d);`

If the function argument `arg` is a number, returns this number as a `lua_Number`. If this argument is absent or is `nil`, returns `d`. Otherwise, raises an error.

### `const char *luaL_optstring (lua_State *L, int arg, const char *d);`

If the function argument `arg` is a string, returns this string. If this argument is absent or is `nil`, returns `d`. Otherwise, raises an error.

### `char *luaL_prepbuffer (luaL_Buffer *B);`

Equivalent to `luaL_prepbuffsize` with the predefined size `LUAL_BUFFERSIZE`.

### `char *luaL_prepbuffsize (luaL_Buffer *B, size_t sz);`

Returns an address to a space of size `sz` where you can copy a string to be added to buffer `B` (see [§luaL_Buffer](/docs/auxiliary-library/#typedef-struct-lual_buffer-lual_buffer)). After copying the string into this space you must call `luaL_addsize` with the size of the string to actually add it to the buffer.

### `void luaL_pushfail (lua_State *L);`

Pushes the **fail** value onto the stack (see [§libraries](/docs/standard-libraries/)).

### `void luaL_pushresult (luaL_Buffer *B);`

Finishes the use of buffer `B` leaving the final string on the top of the stack.

### `void luaL_pushresultsize (luaL_Buffer *B, size_t sz);`

Equivalent to the sequence `luaL_addsize`, `luaL_pushresult`.

### `int luaL_ref (lua_State *L, int t);`

Creates and returns a **reference**, in the table at index `t`, for the object on the top of the stack (and pops the object).

The reference system uses the integer keys of the table. A reference is a unique integer key; `luaL_ref` ensures the uniqueness of the keys it returns. The entry 1 is reserved for internal use. Before the first use of `luaL_ref`, the integer keys of the table should form a proper sequence (no holes), and the value at entry 1 should be false: `nil` if the sequence is empty, `false` otherwise. You should not manually set integer keys in the table after the first use of `luaL_ref`.

You can retrieve an object referred by the reference `r` by calling `lua_rawgeti(L,t,r)` or `lua_geti(L,t,r)`. The function `luaL_unref` frees a reference.

If the object on the top of the stack is `nil`, `luaL_ref` returns the constant `LUA_REFNIL`. The constant `LUA_NOREF` is guaranteed to be different from any reference returned by `luaL_ref`.

### `typedef struct luaL_Reg { const char *name; lua_CFunction func; } luaL_Reg;`

Type for arrays of functions to be registered by `luaL_setfuncs`. `name` is the function name and `func` is a pointer to the function. Any array of `luaL_Reg` must end with a sentinel entry in which both `name` and `func` are `NULL`.

### `void luaL_requiref (lua_State *L, const char *modname, lua_CFunction openf, int glb);`

If `package.loaded[modname]` is not true, calls the function `openf` with the string `modname` as an argument and sets the call result to `package.loaded[modname]`, as if that function has been called through `require`.

If `glb` is true, also stores the module into the global variable `modname`.

Leaves a copy of the module on the stack.

### `void luaL_setfuncs (lua_State *L, const luaL_Reg *l, int nup);`

Registers all functions in the array `l` (see [§luaL_Reg](/docs/auxiliary-library/#typedef-struct-lual_reg--const-char-name-lua_cfunction-func--lual_reg)) into the table on the top of the stack (below optional upvalues, see next).

When `nup` is not zero, all functions are created with `nup` upvalues, initialized with copies of the `nup` values previously pushed on the stack on top of the library table. These values are popped from the stack after the registration.

A function with a `NULL` value represents a placeholder, which is filled with `false`.

### `void luaL_setmetatable (lua_State *L, const char *tname);`

Sets the metatable of the object on the top of the stack as the metatable associated with name `tname` in the registry (see [§luaL_newmetatable](/docs/auxiliary-library/#int-lual_newmetatable-lua_state-l-const-char-tname)).

### `void *luaL_alloc (void *ud, void *ptr, size_t osize, size_t nsize);`

A standard allocator function for Lua (see [`lua_Alloc`](/docs/c-api/#lua_alloc-lua_getallocf-lua_state-l-void-ud)), built on top of the C functions `realloc` and `free`.

### `typedef struct luaL_Stream { FILE *f; lua_CFunction closef; } luaL_Stream;`

The standard representation for *file handles* used by the standard I/O library.

A file handle is implemented as a full userdata, with a metatable called `LUA_FILEHANDLE` (where `LUA_FILEHANDLE` is a macro with the actual metatable's name). The metatable is created by the I/O library (see [`luaL_newmetatable`](/docs/auxiliary-library/#int-lual_newmetatable-lua_state-l-const-char-tname)).

This userdata must start with the structure `luaL_Stream`; it can contain other data after this initial structure. The field `f` points to the corresponding C stream, or it is `NULL` to indicate an incompletely created handle. The field `closef` points to a Lua function that will be called to close the stream when the handle is closed or collected; this function receives the file handle as its sole argument and must return either a true value, in case of success, or a false value plus an error message, in case of error. Once Lua calls this field, it changes the field value to `NULL` to signal that the handle is closed.

### `void *luaL_testudata (lua_State *L, int arg, const char *tname);`

This function works like `luaL_checkudata`, except that, when the test fails, it returns `NULL` instead of raising an error.

### `const char *luaL_tolstring (lua_State *L, int idx, size_t *len);`

Converts any Lua value at the given index to a *C string* in a reasonable format. The resulting string is pushed onto the stack and also returned by the function (see [§constchar](/docs/c-api/#pointers-to-strings)). If `len` is not `NULL`, the function also sets `*len` with the string length.

If the value has a metatable with a `__tostring` field, then `luaL_tolstring` calls the corresponding metamethod with the value as argument, and uses the result of the call as its result.

### `void luaL_traceback (lua_State *L, lua_State *L1, const char *msg, int level);`

Creates and pushes a traceback of the stack `L1`. If `msg` is not `NULL`, it is appended at the beginning of the traceback. The `level` parameter tells at which level to start the traceback.

### `int luaL_typeerror (lua_State *L, int arg, const char *tname);`

Raises a type error for the argument `arg` of the *C function* that called it, using a standard message; `tname` is a “name” for the expected type. This function never returns.

### `const char *luaL_typename (lua_State *L, int index);`

Returns the name of the type of the value at the given index.

### `void luaL_unref (lua_State *L, int t, int ref);`

Releases a reference (see [§luaL_ref](/docs/auxiliary-library/#int-lual_ref-lua_state-l-int-t)). The integer `ref` must be either `LUA_NOREF`, `LUA_REFNIL`, or a reference previously returned by `luaL_ref` and not already released. If `ref` is either `LUA_NOREF` or `LUA_REFNIL` this function does nothing. Otherwise, the entry is removed from the table, so that the referred object can be collected and the reference `ref` can be used again by `luaL_ref`.

### `void luaL_where (lua_State *L, int lvl);`

Pushes onto the stack a string identifying the current position of the control at level `lvl` in the call stack. Typically this string has the following format:

```lua
<chunkname>:<currentline>:
```

*Level 0* is the running function, *level 1* is the function that called the running function, etc.

This function is used to build a prefix for error messages.
