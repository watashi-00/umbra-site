---
title: "4. The Application Program Interface"
description: "This section describes the C API for Lua, that is, the set of C functions available to the host program to communicate with Lua. All API functions and related types and constants"
order: 4
---

This section describes the *C API* for Lua, that is, the set of *C functions* available to the host program to communicate with Lua. All API functions and related types and constants are declared in the header file `lua.h`.

Even when we use the term “function”, any facility in the API may be provided as a macro instead. Except where stated otherwise, all such macros use each of their arguments exactly once (except for the first argument, which is always a Lua state), and so do not generate any hidden side-effects.

As in most *C libraries*, the Lua API functions do not check their arguments for validity or consistency. However, you can change this behavior by compiling Lua with the macro `LUA_USE_APICHECK` defined.

The Lua library is fully reentrant: it has no global variables. It keeps all information it needs in a dynamic structure, called the **Lua state**.

Each Lua state has one or more threads, which correspond to independent, cooperative lines of execution. The type `lua_State` (despite its name) refers to a thread. (Indirectly, through the thread, it also refers to the Lua state associated to the thread.)

A pointer to a thread must be passed as the first argument to every function in the library, except to `lua_newstate`, which creates a Lua state from scratch and returns a pointer to the *main thread* in the new state.

## The Stack

Lua uses a *virtual stack* to pass values to and from C. Each element in this stack represents a Lua value (`nil`, number, string, etc.). Functions in the API can access this stack through the Lua state parameter that they receive.

Whenever Lua calls C, the called function gets a new stack, which is independent of previous stacks and of stacks of *C functions* that are still active. This stack initially contains any arguments to the *C function* and it is where the *C function* can store temporary Lua values and must push its results to be returned to the caller (see [§lua_CFunction](/docs/c-api/#lua_cfunction-lua_tocfunction-lua_state-l-int-index)).

For convenience, most query operations in the API do not follow a strict stack discipline. Instead, they can refer to any element in the stack by using an *index*: A positive index represents an absolute stack position, starting *at 1* as the bottom of the stack; a negative index represents an offset relative to the top of the stack. More specifically, if the stack has <n> elements, then *index 1* represents the first element (that is, the element that was pushed onto the stack first) and *index <n>* represents the last element; *index `-1`* also represents the last element (that is, the element at *the top*) and index *-n* represents the first element.

### Stack Size

When you interact with the Lua API, you are responsible for ensuring consistency. In particular, *you are responsible for controlling stack overflow*. When you call any API function, you must ensure the stack has enough room to accommodate the results.

There is one exception to the above rule: When you call a Lua function without a fixed number of results (see [`lua_call`](/docs/c-api/#void-lua_call-lua_state-l-int-nargs-int-nresults)), Lua ensures that the stack has enough space for all results. However, it does not ensure any extra space. So, before pushing anything on the stack after such a call you should use `lua_checkstack`.

Whenever Lua calls C, it ensures that the stack has space for at least `LUA_MINSTACK` extra elements; that is, you can safely push up to `LUA_MINSTACK` values into it. `LUA_MINSTACK` is defined as 20, so that usually you do not have to worry about stack space unless your code has loops pushing elements onto the stack. Whenever necessary, you can use the function `lua_checkstack` to ensure that the stack has enough space for pushing new elements.

### Valid and Acceptable Indices

Any function in the API that receives stack indices works only with *valid indices* or *acceptable indices*.

A **valid index** is an index that refers to a position that stores a modifiable Lua value. It comprises stack indices *between 1* and the stack top (`1 ≤ abs(index) ≤ top`)

plus **pseudo-indices**, which represent some positions that are accessible to *C code* but that are not in the stack. Pseudo-indices are used to access the registry (see [§registry](/docs/c-api/#registry)) and the upvalues of a *C function* (see [§c-closure](/docs/c-api/#c-closures)).

Functions that do not need a specific mutable position, but only a value (e.g., query functions), can be called with acceptable indices. An **acceptable index** can be any valid index, but it also can be any positive index after the stack top within the space allocated for the stack, that is, indices up to the stack size. (Note that 0 is never an acceptable index.) Indices to upvalues (see [§c-closure](/docs/c-api/#c-closures)) greater than the real number of upvalues in the current *C function* are also acceptable (but invalid). Except when noted otherwise, functions in the API work with acceptable indices.

Acceptable indices serve to avoid extra tests against the stack top when querying the stack. For instance, a *C function* can query its third argument without the need to check whether there is a third argument, that is, without the need to check whether 3 is a valid index.

For functions that can be called with acceptable indices, any non-valid index is treated as if it contains a value of a virtual type `LUA_TNONE`, which behaves like a nil value.

### Pointers to Strings

Several functions in the API have parameters that are pointers to C strings (`const char*`). Some of these parameters have an associated length (`size_t`). Unless stated otherwise, when there is an associated length, the string can contain embedded zeros; moreover, the pointer can be `NULL` if the length is zero. When there is no associated length, the pointer must point to a zero-terminated string. In any case, the string contents should remain unchanged until the function returns.

Several functions in the API also return pointers (`const char*`) to Lua strings in the stack. (See `lua_pushfstring`, `lua_pushlstring`, `lua_pushstring`, and `lua_tolstring`. See also `luaL_checklstring`, `luaL_checkstring`, and `luaL_tolstring` in the auxiliary library.)

In general, Lua's garbage collection can free or move memory and then invalidate pointers to strings handled by a Lua state. To allow a safe use of these pointers, the API guarantees that any pointer to a string in a stack index is valid while the string value at that index is not removed from the stack. (It can be moved to another index, though.) When the index is a pseudo-index (referring to an upvalue), the pointer is valid while the corresponding call is active and the corresponding upvalue is not modified.

Some functions in the debug interface also return pointers to strings, namely `lua_getlocal`, `lua_getupvalue`, `lua_setlocal`, and `lua_setupvalue`. For these functions, the pointer is guaranteed to be valid while the caller function is active and the given closure (if one was given) is in the stack.

Except for these guarantees, the garbage collector is free to invalidate any pointer to internal strings.

## C Closures

When a *C function* is created, it is possible to associate some values with it, thus creating a ***C closure*** (see [§lua_pushcclosure](/docs/c-api/#void-lua_pushcclosure-lua_state-l-lua_cfunction-fn-int-n)); these values are called **upvalues** and are accessible to the function whenever it is called.

Whenever a *C function* is called, its upvalues are located at specific pseudo-indices. These pseudo-indices are produced by the macro `lua_upvalueindex`. The first upvalue associated with a function is at index `lua_upvalueindex(1)`, and so on. Any access to `lua_upvalueindex(<n>)`, where <n> is greater than the number of upvalues of the current function (but not greater than 256, which is one plus the maximum number of upvalues in a closure), produces an acceptable but invalid index.

A *C closure* can also change the values of its corresponding upvalues.

## Registry

Lua provides a **registry**, a predefined table that can be used by any *C code* to store whatever Lua values it needs to store. The registry table is always accessible at pseudo-index `LUA_REGISTRYINDEX`. Any *C library* can store data into this table, but it must take care to choose keys that are different from those used by other libraries, to avoid collisions. Typically, you should use as key a string containing your library name, or a light userdata with the address of a *C object* in your code, or any Lua object created by your code. As with variable names, string keys starting with an underscore followed by uppercase letters are reserved for Lua.

The integer keys in the registry are used by the reference mechanism (see [§luaL_ref](/docs/auxiliary-library/#int-lual_ref-lua_state-l-int-t)), with some predefined values. Therefore, integer keys in the registry must not be used for other purposes.

When you create a new Lua state, its registry comes with some predefined values. These predefined values are indexed with integer keys defined as constants in `lua.h`. The following constants are defined:

- **`LUA_RIDX_MAINTHREAD`**: At this index the registry has the main thread of the state. (The main thread is the one created together with the state.)

- **`LUA_RIDX_GLOBALS`**: At this index the registry has the *global environment*.

## Error Handling in C

Internally, Lua uses the C `longjmp` facility to handle errors. (Lua will use exceptions if you compile it as C++; search for `LUAI_THROW` in the source code for details.) When Lua faces any error, such as a *memory allocation error* or a type error, it *raises* an error; that is, it does a long jump. A *protected environment* uses `setjmp` to set a recovery point; any error jumps to the most recent active recovery point.

Inside a *C function* you can raise an error explicitly by calling `lua_error`.

Most functions in the API can raise an error, for instance due to a *memory allocation error*. The documentation for each function indicates whether it can raise errors.

If an error happens outside any protected environment, Lua calls a **panic function** (see `lua_atpanic`) and then calls `abort`, thus exiting the host application. Your panic function can avoid this exit by never returning (e.g., doing a long jump to your own recovery point outside Lua).

The panic function, as its name implies, is a mechanism of last resort. Programs should avoid it. As a general rule, when a *C function* is called by Lua with a Lua state, it can do whatever it wants on that Lua state, as it should be already protected. However, when C code operates on other Lua states (e.g., a Lua-state argument to the function, a Lua state stored in the registry, or the result of `lua_newthread`), it should use them only in API calls that cannot raise errors.

The panic function runs as if it were a *message handler* (see [§error](/docs/standard-libraries/#error-message--level)); in particular, the error object is on the top of the stack. However, there is no guarantee about stack space. To push anything on the stack, the panic function must first check the available space (see [§stacksize](/docs/c-api/#stack-size)).

### Status Codes

Several functions that report errors in the API use the following status codes to indicate different kinds of errors or other conditions:

- **`LUA_OK` (0)**: no errors.

- **`LUA_ERRRUN`**: a runtime error.

- **`LUA_ERRMEM`**: *memory allocation error*. For such errors, Lua does not call the *message handler*.

- **`LUA_ERRERR`**: stack overflow while running the *message handler* due to another stack overflow. More often than not, this error is the result of some other error while running a message handler. An error in a message handler will call the handler again, which will generate the error again, and so on, until this loop exhausts the stack and cause this error.

- **`LUA_ERRSYNTAX`**: syntax error during precompilation or format error in a binary chunk.

- **`LUA_YIELD`**: the thread (coroutine) yields.

- **`LUA_ERRFILE`**: a file-related error; e.g., it cannot open or read the file.

These constants are defined in the header file `lua.h`.

## Handling Yields in C

Internally, Lua uses the C `longjmp` facility to yield a coroutine. Therefore, if a *C function* `foo` calls an API function and this API function yields (directly or indirectly by calling another function that yields), Lua cannot return to `foo` any more, because the `longjmp` removes its frame from the *C stack*.

To avoid this kind of problem, Lua raises an error whenever it tries to yield across an API call, except for three functions: `lua_yieldk`, `lua_callk`, and `lua_pcallk`. All those functions receive a **continuation function** (as a parameter named `k`) to continue execution after a yield.

We need to set some terminology to explain continuations. We have a *C function* called from Lua which we will call the *original function*. This original function then calls one of those three functions in the C API, which we will call the *callee function*, that then yields the current thread. This can happen when the callee function is `lua_yieldk`, or when the callee function is either `lua_callk` or `lua_pcallk` and the function called by them yields.

Suppose the running thread yields while executing the callee function. After the thread resumes, it eventually will finish running the callee function. However, the callee function cannot return to the original function, because its frame in the *C stack* was destroyed by the yield. Instead, Lua calls a **continuation function**, which was given as an argument to the callee function. As the name implies, the continuation function should continue the task of the original function.

As an illustration, consider the following function:

```lua
int original_function (lua_State *L) {
  ...     /* code 1 */
  status = lua_pcall(L, n, m, h);  /* calls Lua */
  ...     /* code 2 */
}
```

Now we want to allow the Lua code being run by `lua_pcall` to yield. First, we can rewrite our function like here:

```lua
int k (lua_State *L, int status, lua_KContext ctx) {
  ...  /* code 2 */
}

int original_function (lua_State *L) {
  ...     /* code 1 */
  return k(L, lua_pcall(L, n, m, h), ctx);
}
```

In the above code, the new function `k` is a *continuation function* (with type `lua_KFunction`), which should do all the work that the original function was doing after calling `lua_pcall`. Now, we must inform Lua that it must call `k` if the Lua code being executed by `lua_pcall` gets interrupted in some way (errors or yielding), so we rewrite the code as here, replacing `lua_pcall` by `lua_pcallk`:

```lua
int original_function (lua_State *L) {
  ...     /* code 1 */
  return k(L, lua_pcallk(L, n, m, h, ctx2, k), ctx1);
}
```

Note the external, explicit call to the continuation: Lua will call the continuation only if needed, that is, in case of errors or resuming after a yield. If the called function returns normally without ever yielding, `lua_pcallk` (and `lua_callk`) will also return normally. (Of course, instead of calling the continuation in that case, you can do the equivalent work directly inside the original function.)

Besides the Lua state, the continuation function has two other parameters: the final status of the call and the context value (`ctx`) that was passed originally to `lua_pcallk`. Lua does not use this context value; it only passes this value from the original function to the continuation function. For `lua_pcallk`, the status is the same value that would be returned by `lua_pcallk`, except that it is `LUA_YIELD` when being executed after a yield (instead of `LUA_OK`). For `lua_yieldk` and `lua_callk`, the status is always `LUA_YIELD` when Lua calls the continuation. (For these two functions, Lua will not call the continuation in case of errors, because they do not handle errors.) Similarly, when using `lua_callk`, you should call the continuation function with `LUA_OK` as the status. (For `lua_yieldk`, there is not much point in calling directly the continuation function, because `lua_yieldk` usually does not return.)

Lua treats the continuation function as if it were the original function. The continuation function receives the same Lua stack from the original function, in the same state it would be if the callee function had returned. (For instance, after a `lua_callk` the function and its arguments are removed from the stack and replaced by the results from the call.) It also has the same upvalues. Whatever it returns is handled by Lua as if it were the return of the original function.

## Functions and Types

Here we list all functions and types from the *C API* in alphabetical order. Each function has an indicator like this:

The first field, `o`, specifies how many elements the function pops from the stack. The second field, `p`, specifies how many elements the function pushes onto the stack. (Any function always pushes its results after popping its arguments.) A field in the form `x|y` means the function can push (or pop) `x` or `y` elements, depending on the situation; an interrogation mark `?` means that we cannot know how many elements the function pops/pushes by looking only at its arguments. (For instance, they may depend on what is in the stack.) The third field, `x`, tells whether the function may raise errors: `-` means the function never raises any error; `m` means the function may raise only out-of-memory errors; `v` means the function may raise the errors explained in the text; `e` means the function can run arbitrary Lua code, either directly or through metamethods, and therefore may raise any errors.

All functions that explicitly create a new object (string, closure, table, full userdata, thread) conditionally call the garbage collector and, therefore, can execute arbitrary finalizers.

### `int lua_absindex (lua_State *L, int idx);`

Converts the *acceptable index* `idx` into an equivalent *absolute index* (that is, one that does not depend on the stack size).

### `typedef void * (*lua_Alloc) (void *ud, void *ptr, size_t osize, size_t nsize);`

The type of the *memory-allocator function* used by Lua states. The allocator function must provide a functionality similar to `realloc`, but not exactly the same. Its arguments are `ud`, an opaque pointer passed to `lua_newstate`; `ptr`, a pointer to the block being allocated/reallocated/freed; `osize`, the original size of the block or some code about what is being allocated; and `nsize`, the new size of the block.

When `ptr` is not `NULL`, `osize` is the size of the block pointed by `ptr`, that is, the size given when it was allocated or reallocated.

When `ptr` is `NULL`, `osize` encodes the kind of object that Lua is allocating. `osize` is any of `LUA_TSTRING`, `LUA_TTABLE`, `LUA_TFUNCTION`, `LUA_TUSERDATA`, or `LUA_TTHREAD` when (and only when) Lua is creating a new object of that type. When `osize` is some other value, Lua is allocating memory for something else.

Lua assumes the following behavior from the allocator function:

When `nsize` is zero, the allocator must behave like `free` and then return `NULL`.

When `nsize` is not zero, the allocator must behave like `realloc`. In particular, the allocator returns `NULL` if and only if it cannot fulfill the request.

Here is a simple implementation for the *allocator function*, corresponding to the function `luaL_alloc` from the auxiliary library.

```lua
void *luaL_alloc (void *ud, void *ptr, size_t osize,
                                       size_t nsize) {
  (void)ud;  (void)osize;  /* not used */
  if (nsize == 0) {
    free(ptr);
    return NULL;
  }
  else
    return realloc(ptr, nsize);
}
```

Note that *ISO C* ensures that `free(NULL)` has no effect and that `realloc(NULL,size)` is equivalent to `malloc(size)`.

### `void lua_arith (lua_State *L, int op);`

Performs an arithmetic or bitwise operation over the two values (or one, in the case of negations) at the top of the stack, with the value on the top being the second operand, pops these values, and pushes the result of the operation. The function follows the semantics of the corresponding Lua operator (that is, it may call metamethods).

The value of `op` must be one of the following constants:

- **`LUA_OPADD`**: performs addition (`+`)

- **`LUA_OPSUB`**: performs subtraction (`-`)

- **`LUA_OPMUL`**: performs multiplication (`*`)

- **`LUA_OPDIV`**: performs float division (`/`)

- **`LUA_OPIDIV`**: performs floor division (`//`)

- **`LUA_OPMOD`**: performs modulo (`%`)

- **`LUA_OPPOW`**: performs exponentiation (`^`)

- **`LUA_OPUNM`**: performs mathematical negation (unary `-`)

- **`LUA_OPBNOT`**: performs bitwise NOT (`~`)

- **`LUA_OPBAND`**: performs bitwise AND (`&`)

- **`LUA_OPBOR`**: performs bitwise OR (`|`)

- **`LUA_OPBXOR`**: performs bitwise exclusive OR (`~`)

- **`LUA_OPSHL`**: performs left shift (`<<`)

- **`LUA_OPSHR`**: performs right shift (`>>`)

### `lua_CFunction lua_atpanic (lua_State *L, lua_CFunction panicf);`

Sets a new panic function and returns the old one (see [§C-error](/docs/c-api/#error-handling-in-c)).

### `void lua_call (lua_State *L, int nargs, int nresults);`

Calls a function. Like regular Lua calls, `lua_call` respects the `__call` metamethod. So, here the word “function” means any callable value.

To do a call you must use the following protocol: first, the function to be called is pushed onto the stack; then, the arguments to the call are pushed in direct order; that is, the first argument is pushed first. Finally you call `lua_call`; `nargs` is the number of arguments that you pushed onto the stack. When the function returns, all arguments and the function value are popped and the call results are pushed onto the stack. The number of results is adjusted to `nresults`, unless `nresults` is `LUA_MULTRET`, which makes all results from the function to be pushed. In the first case, an explicit number of results, the caller must ensure that the stack has space for the returned values. In the second case, all results, Lua takes care that the returned values fit into the stack space, but it does not ensure any extra space in the stack. The function results are pushed onto the stack in direct order (the first result is pushed first), so that after the call the last result is on the top of the stack.

The maximum value for `nresults` is 250.

Any error while calling and running the function is propagated upwards (with a `longjmp`).

The following example shows how the host program can do the equivalent of this Lua code:

```lua
a = f("how", t.x, 14)
```

Here it is *in C*:

```lua
lua_getglobal(L, "f");                  /* function to be called */
lua_pushliteral(L, "how");                       /* 1st argument */
lua_getglobal(L, "t");                    /* table to be indexed */
lua_getfield(L, -1, "x");        /* push result of t.x (2nd arg) */
lua_remove(L, -2);                  /* remove 't' from the stack */
lua_pushinteger(L, 14);                          /* 3rd argument */
lua_call(L, 3, 1);     /* call 'f' with 3 arguments and 1 result */
lua_setglobal(L, "a");                         /* set global 'a' */
```

Note that the code above is *balanced*: at its end, the stack is back to its original configuration. This is considered good programming practice.

### `void lua_callk (lua_State *L, int nargs, int nresults, lua_KContext ctx, lua_KFunction k);`

This function behaves exactly like `lua_call`, but allows the called function to yield (see [§continuations](/docs/c-api/#handling-yields-in-c)).

### `typedef int (*lua_CFunction) (lua_State *L);`

Type for *C functions*.

In order to communicate properly with Lua, a *C function* must use the following protocol, which defines the way parameters and results are passed: a *C function* receives its arguments from Lua in its stack in direct order (the first argument is pushed first). So, when the function starts, `lua_gettop(L)` returns the number of arguments received by the function. The first argument (if any) is at index 1 and its last argument is at index `lua_gettop(L)`. To return values to Lua, a *C function* just pushes them onto the stack, in direct order (the first result is pushed first), and returns in C the number of results. Any other value in the stack below the results will be properly discarded by Lua. Like a Lua function, a *C function* called by Lua can also return many results.

As an example, the following function receives a variable number of numeric arguments and returns their average and their sum:

```lua
static int foo (lua_State *L) {
  int n = lua_gettop(L);    /* number of arguments */
  lua_Number sum = 0.0;
  int i;
  for (i = 1; i <= n; i++) {
    if (!lua_isnumber(L, i)) {
      lua_pushliteral(L, "incorrect argument");
      lua_error(L);
    }
    sum += lua_tonumber(L, i);
  }
  lua_pushnumber(L, sum/n);        /* first result */
  lua_pushnumber(L, sum);         /* second result */
  return 2;                   /* number of results */
}
```

### `int lua_checkstack (lua_State *L, int n);`

Ensures that the stack has space for at least `n` extra elements, that is, that you can safely push up to `n` values into it. It returns false if it cannot fulfill the request, either because it would cause the stack to be greater than a fixed maximum size (typically at least several thousand elements) or because it cannot allocate memory for the extra space. This function never shrinks the stack; if the stack already has space for the extra elements, it is left unchanged.

### `void lua_close (lua_State *L);`

Close all active to-be-closed variables in the main thread, release all objects in the given Lua state (calling the corresponding garbage-collection metamethods, if any), and frees all dynamic memory used by this state.

On several platforms, you may not need to call this function, because all resources are naturally released when the host program ends. On the other hand, long-running programs that create multiple states, such as daemons or web servers, will probably need to close states as soon as they are not needed.

### `void lua_closeslot (lua_State *L, int index);`

Close the to-be-closed slot at the given index and set its value to `nil`. The index must be the last index previously marked to be closed (see [§lua_toclose](/docs/c-api/#void-lua_toclose-lua_state-l-int-index)) that is still active (that is, not closed yet).

A `__close` metamethod cannot yield when called through this function.

### `int lua_closethread (lua_State *L, lua_State *from);`

Resets a thread, cleaning its call stack and closing all pending to-be-closed variables. The parameter `from` represents the coroutine that is resetting `L`. If there is no such coroutine, this parameter can be `NULL`.

Unless `L` is equal to `from`, the call returns a status code: `LUA_OK` for no errors in the thread (either the original error that stopped the thread or errors in closing methods), or an error status otherwise. In case of error, the error object is put on the top of the stack.

If `L` is equal to `from`, it corresponds to a thread closing itself. In that case, the call does not return; instead, the resume that (re)started the thread returns. The thread must be running inside a resume.

This function raises an error if a coroutine tries to close itself in a non-yieldable place (see [`coroutine.close`](/docs/standard-libraries/#coroutineclose-co)).

### `int lua_compare (lua_State *L, int index1, int index2, int op);`

Compares two Lua values. Returns 1 if the value at index `index1` satisfies `op` when compared with the value at index `index2`, following the semantics of the corresponding Lua operator (that is, it may call metamethods). Otherwise *returns 0*. Also *returns 0* if any of the indices is not valid.

The value of `op` must be one of the following constants:

- **`LUA_OPEQ`**: compares for equality (`==`)

- **`LUA_OPLT`**: compares for less than (`<`)

- **`LUA_OPLE`**: compares for less or equal (`<=`)

### `void lua_concat (lua_State *L, int n);`

Concatenates the `n` values at the top of the stack, pops them, and leaves the result on the top. If *`n` is 1*, the result is the single value on the stack (that is, the function does nothing); if `n` is 0, the result is the empty string. Concatenation is performed following the usual semantics of Lua (see [§concat](/docs/the-language/#concatenation)).

### `void lua_copy (lua_State *L, int fromidx, int toidx);`

Copies the element at index `fromidx` into the valid index `toidx`, replacing the value at that position. Values at other positions are not affected.

### `void lua_createtable (lua_State *L, int nseq, int nrec);`

Creates a new empty table and pushes it onto the stack. Parameter `nseq` is a hint for how many elements the table will have as a sequence; parameter `nrec` is a hint for how many other elements the table will have. Lua may use these hints to preallocate memory for the new table. This preallocation may help performance when you know in advance how many elements the table will have. Otherwise you should use the function `lua_newtable`.

### `int lua_dump (lua_State *L, lua_Writer writer, void *data, int strip);`

Dumps a function as a binary chunk. Receives a Lua function on the top of the stack and produces a binary chunk that, if loaded again, results in a function equivalent to the one dumped. As it produces parts of the chunk, `lua_dump` calls function `writer` (see [§lua_Writer](/docs/c-api/#typedef-int-lua_writer-lua_state-l-const-void-p-size_t-sz-void-ud)) with the given `data` to write them.

The function `lua_dump` fully preserves the Lua stack through the calls to the writer function, except that it may push some values for internal use before the first call, and it restores the stack size to its original size after the last call.

If `strip` is true, the binary representation may not include all debug information about the function, to save space.

The value returned is the error code returned by the last call to the writer; *0 means* no errors.

### `int lua_error (lua_State *L);`

Raises a Lua error, using the value on the top of the stack as the error object. This function does a long jump, and therefore never returns (see [§luaL_error](/docs/auxiliary-library/#int-lual_error-lua_state-l-const-char-fmt)).

### `int lua_gc (lua_State *L, int what, ...);`

Controls the garbage collector.

This function performs several tasks, according to the value of the parameter `what`. For options that need extra arguments, they are listed after the option.

- **`LUA_GCCOLLECT`**: Performs a full garbage-collection cycle.

- **`LUA_GCSTOP`**: Stops the garbage collector.

- **`LUA_GCRESTART`**: Restarts the garbage collector.

- **`LUA_GCCOUNT`**: Returns the current amount of memory (in Kbytes) in use by Lua.

- **`LUA_GCCOUNTB`**: Returns the remainder of dividing the current amount of bytes of memory in use by Lua by 1024.

- **`LUA_GCSTEP` (size_t n)**: Performs a step of garbage collection.

- **`LUA_GCISRUNNING`**: Returns a boolean that tells whether the collector is running (i.e., not stopped).

- **`LUA_GCINC`**: Changes the collector to incremental mode. Returns the previous mode (`LUA_GCGEN` or `LUA_GCINC`).

- **`LUA_GCGEN`**: Changes the collector to generational mode. Returns the previous mode (`LUA_GCGEN` or `LUA_GCINC`).

- **`LUA_GCPARAM` (int param, int val)**: Changes and/or returns the value of a parameter of the collector. If `val` is -1, the call only returns the current value. The argument `param` must have one of the following values: - **`LUA_GCPMINORMUL`**: The minor multiplier. - **`LUA_GCPMAJORMINOR`**: The major-minor multiplier. - **`LUA_GCPMINORMAJOR`**: The minor-major multiplier. - **`LUA_GCPPAUSE`**: The garbage-collector pause. - **`LUA_GCPSTEPMUL`**: The step multiplier. - **`LUA_GCPSTEPSIZE`**: The step size.

For more details about these options, see `collectgarbage`.

This function should not be called by a finalizer.

### `lua_Alloc lua_getallocf (lua_State *L, void **ud);`

Returns the *memory-allocator function* of a given state. If `ud` is not `NULL`, Lua stores in `*ud` the opaque pointer given when the memory-allocator function was set.

### `int lua_getfield (lua_State *L, int index, const char *k);`

Pushes onto the stack the value `t[k]`, where `t` is the value at the given index. As in Lua, this function may trigger a metamethod for the “index” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

Returns the type of the pushed value.

### `void *lua_getextraspace (lua_State *L);`

Returns a pointer to a raw memory area associated with the given Lua state. The application can use this area for any purpose; Lua does not use it for anything.

Each new thread has this area initialized with a copy of the area of the *main thread*.

By default, this area has the size of a pointer to void, but you can recompile Lua with a different size for this area. (See `LUA_EXTRASPACE` in `luaconf.h`.)

### `int lua_getglobal (lua_State *L, const char *name);`

Pushes onto the stack the value of the global `name`. Returns the type of that value.

### `int lua_geti (lua_State *L, int index, lua_Integer i);`

Pushes onto the stack the value `t[i]`, where `t` is the value at the given index. As in Lua, this function may trigger a metamethod for the “index” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

Returns the type of the pushed value.

### `int lua_getmetatable (lua_State *L, int index);`

If the value at the given index has a metatable, the function pushes that metatable onto the stack and *returns 1*. Otherwise, the function *returns 0* and pushes nothing on the stack.

### `int lua_gettable (lua_State *L, int index);`

Pushes onto the stack the value `t[k]`, where `t` is the value at the given index and `k` is the value on the top of the stack.

This function pops the key from the stack, pushing the resulting value in its place. As in Lua, this function may trigger a metamethod for the “index” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

Returns the type of the pushed value.

### `int lua_gettop (lua_State *L);`

Returns the index of the top element in the stack. Because indices start *at 1*, this result is equal to the number of elements in the stack; in particular, *0 means* an empty stack.

### `int lua_getiuservalue (lua_State *L, int index, int n);`

Pushes onto the stack the `n`-th user value associated with the full userdata at the given index and returns the type of the pushed value.

If the userdata does not have that value, pushes `nil` and returns `LUA_TNONE`.

### `void lua_insert (lua_State *L, int index);`

Moves the top element into the given valid index, shifting up the elements above this index to open space. This function cannot be called with a pseudo-index, because a pseudo-index is not an actual stack position.

### `typedef ... lua_Integer;`

The type of integers in Lua.

By default this type is `long long`, (usually a 64-bit two's complement integer), but that can be changed to `long` or `int` (usually a 32-bit two's complement integer). (See `LUA_INT_TYPE` in `luaconf.h`.)

Lua also defines the constants `LUA_MININTEGER` and `LUA_MAXINTEGER`, with the minimum and the maximum values that fit in this type.

### `int lua_isboolean (lua_State *L, int index);`

Returns 1 if the value at the given index is a boolean, and *0 otherwise*.

### `int lua_iscfunction (lua_State *L, int index);`

Returns 1 if the value at the given index is a *C function*, and *0 otherwise*.

### `int lua_isfunction (lua_State *L, int index);`

Returns 1 if the value at the given index is a function (either C or Lua), and *0 otherwise*.

### `int lua_isinteger (lua_State *L, int index);`

Returns 1 if the value at the given index is an integer (that is, the value is a number and is represented as an integer), and *0 otherwise*.

### `int lua_islightuserdata (lua_State *L, int index);`

Returns 1 if the value at the given index is a light userdata, and *0 otherwise*.

### `int lua_isnil (lua_State *L, int index);`

Returns 1 if the value at the given index is `nil`, and *0 otherwise*.

### `int lua_isnone (lua_State *L, int index);`

Returns 1 if the given index is not valid, and *0 otherwise*.

### `int lua_isnoneornil (lua_State *L, int index);`

Returns 1 if the given index is not valid or if the value at this index is `nil`, and *0 otherwise*.

### `int lua_isnumber (lua_State *L, int index);`

Returns 1 if the value at the given index is a number or a string convertible to a number, and *0 otherwise*.

### `int lua_isstring (lua_State *L, int index);`

Returns 1 if the value at the given index is a string or a number (which is always convertible to a string), and *0 otherwise*.

### `int lua_istable (lua_State *L, int index);`

Returns 1 if the value at the given index is a table, and *0 otherwise*.

### `int lua_isthread (lua_State *L, int index);`

Returns 1 if the value at the given index is a thread, and *0 otherwise*.

### `int lua_isuserdata (lua_State *L, int index);`

Returns 1 if the value at the given index is a userdata (either full or light), and *0 otherwise*.

### `int lua_isyieldable (lua_State *L);`

Returns 1 if the given coroutine can yield, and *0 otherwise*.

### `typedef ... lua_KContext;`

The type for continuation-function contexts. It must be a numeric type. This type is defined as `intptr_t` when `intptr_t` is available, so that it can store pointers too. Otherwise, it is defined as `ptrdiff_t`.

### `typedef int (*lua_KFunction) (lua_State *L, int status, lua_KContext ctx);`

Type for continuation functions (see [§continuations](/docs/c-api/#handling-yields-in-c)).

### `void lua_len (lua_State *L, int index);`

Returns the length of the value at the given index. It is equivalent to the `#` operator in Lua (see [§len-op](/docs/the-language/#the-length-operator)) and may trigger a metamethod for the “length” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)). The result is pushed on the stack.

### `int lua_load (lua_State *L, lua_Reader reader, void *data, const char *chunkname, const char *mode);`

Loads a Lua chunk without running it. If there are no errors, `lua_load` pushes the compiled chunk as a Lua function on top of the stack. Otherwise, it pushes an error message.

The `lua_load` function uses a user-supplied `reader` function to read the chunk (see [§lua_Reader](/docs/c-api/#typedef-const-char--lua_reader-lua_state-l-void-data-size_t-size)). The `data` argument is an opaque value passed to the reader function.

The `chunkname` argument gives a name to the chunk, which is used for error messages and in debug information (see [§debugI](/docs/c-api/#the-debug-interface)).

`lua_load` automatically detects whether the chunk is text or binary and loads it accordingly (see program `luac`). The string `mode` works as in function `load`, with the addition that a `NULL` value is equivalent to the string `bt`. Moreover, it may have a `B` instead of a `b`, meaning a *fixed buffer* with the binary dump.

A fixed buffer means that the address returned by the reader function will contain the chunk until everything created by the chunk has been collected; therefore, Lua can avoid copying to internal structures some parts of the chunk. (In general, a fixed buffer would keep its contents until the end of the program, for instance with the chunk in ROM.) Moreover, for a fixed buffer, the reader function should return the entire chunk in the first read. (As an example, `luaL_loadbufferx` does that, which means that you can use it to load fixed buffers.)

The function `lua_load` fully preserves the Lua stack through the calls to the reader function, except that it may push some values for internal use before the first call, and it restores the stack size to its original size plus one (for the pushed result) after the last call.

`lua_load` can return `LUA_OK`, `LUA_ERRSYNTAX`, or `LUA_ERRMEM`. The function may also return other values corresponding to errors raised by the read function (see [§statuscodes](/docs/c-api/#status-codes)).

If the resulting function has upvalues, its first upvalue is set to the value of the *global environment* stored at index `LUA_RIDX_GLOBALS` in the registry (see [§registry](/docs/c-api/#registry)). When loading main chunks, this upvalue will be the `_ENV` variable (see [§globalenv](/docs/basic-concepts/#scopes-variables-and-environments)). Other upvalues are initialized with `nil`.

### `lua_State *lua_newstate (lua_Alloc f, void *ud, unsigned int seed);`

Creates a new independent state and returns its main thread. Returns `NULL` if it cannot create the state (due to lack of memory). The argument `f` is the *allocator function*; Lua will do all memory allocation for this state through this function (see [`lua_Alloc`](/docs/c-api/#lua_alloc-lua_getallocf-lua_state-l-void-ud)). The second argument, `ud`, is an opaque pointer that Lua passes to the allocator in every call. The third argument, `seed`, is a seed for the hashing of strings.

### `void lua_newtable (lua_State *L);`

Creates a new empty table and pushes it onto the stack. It is equivalent to `lua_createtable(L,0,0)`.

### `lua_State *lua_newthread (lua_State *L);`

Creates a new thread, pushes it on the stack, and returns a pointer to a `lua_State` that represents this new thread. The new thread returned by this function shares with the original thread its global environment, but has an independent execution stack.

Threads are subject to garbage collection, like any Lua object.

### `void *lua_newuserdatauv (lua_State *L, size_t size, int nuvalue);`

This function creates and pushes on the stack a new full userdata, with `nuvalue` associated Lua values, called `user values`, plus an associated block of raw memory with `size` bytes.

The user values can be set and read with the functions `lua_setiuservalue` and `lua_getiuservalue`. The block of memory is suitably aligned for any *ISO C* object. (See macro `LUAI_MAXALIGN` in file `luaconf.h` for other alignment requirements.)

The function returns the address of the block of memory. Lua ensures that this address is valid as long as the corresponding userdata is alive (see [§GC](/docs/basic-concepts/#garbage-collection)). Moreover, if the userdata is marked for finalization (see [§finalizers](/docs/basic-concepts/#garbage-collection-metamethods)), its address is valid at least until the call to its finalizer.

### `int lua_next (lua_State *L, int index);`

Pops a key from the stack, and pushes a key–value pair from the table at the given index, the “next” pair after the given key. If there are no more elements in the table, then `lua_next` *returns 0* and pushes nothing.

A typical table traversal looks like this:

```lua
/* table is in the stack at index 't' */
lua_pushnil(L);  /* first key */
while (lua_next(L, t) != 0) {
  /* uses 'key' (at index -2) and 'value' (at index -1) */
  printf("%s - %s\n",
         lua_typename(L, lua_type(L, -2)),
         lua_typename(L, lua_type(L, -1)));
  /* removes 'value'; keeps 'key' for next iteration */
  lua_pop(L, 1);
}
```

While traversing a table, avoid calling `lua_tolstring` directly on a key, unless you know that the key is actually a string. Recall that `lua_tolstring` may change the value at the given index; this confuses the next call to `lua_next`.

This function may raise an error if the given key is neither `nil` nor present in the table.

See function `next` for more details about the traversal.

### `typedef ... lua_Number;`

The type of floats in Lua.

By default this type is double, but that can be changed to a single float or a long double. (See `LUA_FLOAT_TYPE` in `luaconf.h`.)

### `int lua_numbertointeger (lua_Number n, lua_Integer *p);`

Tries to convert a Lua float to a Lua integer; the float `n` must have an integral value. If that value is within the range of Lua integers, it is converted to an integer and assigned to `*p`. The macro results in a boolean indicating whether the conversion was successful. (Note that this range test can be tricky to do correctly without this macro, due to rounding.)

This macro may evaluate its arguments more than once.

### `unsigned lua_numbertocstring (lua_State *L, int idx, char *buff);`

Converts the number at acceptable index `idx` to a string and puts the result in `buff`. The buffer must have a size of at least `LUA_N2SBUFFSZ` bytes. The conversion follows a non-specified format (see [§coercion](/docs/the-language/#coercions-and-conversions)). The function returns the number of bytes written to the buffer (including the final zero), or zero if the value at `idx` is not a number.

### `int lua_pcall (lua_State *L, int nargs, int nresults, int msgh);`

Calls a function (or a callable object) in protected mode.

Both `nargs` and `nresults` have the same meaning as in `lua_call`. If there are no errors during the call, `lua_pcall` behaves exactly like `lua_call`. However, if there is any error, `lua_pcall` catches it, pushes a single value on the stack (the error object), and returns an error code. Like `lua_call`, `lua_pcall` always removes the function and its arguments from the stack.

If `msgh` is 0, then the error object returned on the stack is exactly the original error object. Otherwise, `msgh` is the stack index of a *message handler*. (This index cannot be a pseudo-index.) In case of runtime errors, this handler will be called with the error object and its return value will be the object returned on the stack by `lua_pcall`.

Typically, the message handler is used to add more debug information to the error object, such as a stack traceback. Such information cannot be gathered after the return of `lua_pcall`, since by then the stack has unwound.

The `lua_pcall` function returns one of the following status codes: `LUA_OK`, `LUA_ERRRUN`, `LUA_ERRMEM`, or `LUA_ERRERR`.

### `int lua_pcallk (lua_State *L, int nargs, int nresults, int msgh, lua_KContext ctx, lua_KFunction k);`

This function behaves exactly like `lua_pcall`, except that it allows the called function to yield (see [§continuations](/docs/c-api/#handling-yields-in-c)).

### `void lua_pop (lua_State *L, int n);`

Pops `n` elements from the stack. It is implemented as a macro over `lua_settop`.

### `void lua_pushboolean (lua_State *L, int b);`

Pushes a boolean value with value `b` onto the stack.

### `void lua_pushcclosure (lua_State *L, lua_CFunction fn, int n);`

Pushes a new *C closure* onto the stack. This function receives a pointer to a *C function* and pushes onto the stack a Lua value of type `function` that, when called, invokes the corresponding *C function*. The parameter `n` tells how many upvalues this function will have (see [§c-closure](/docs/c-api/#c-closures)).

Any function to be callable by Lua must follow the correct protocol to receive its parameters and return its results (see [§lua_CFunction](/docs/c-api/#lua_cfunction-lua_tocfunction-lua_state-l-int-index)).

When a *C function* is created, it is possible to associate some values with it, the so called upvalues; these upvalues are then accessible to the function whenever it is called. This association is called a **C closure** (see [§c-closure](/docs/c-api/#c-closures)). To create a *C closure*, first the initial values for its upvalues must be pushed onto the stack. (When there are multiple upvalues, the first value is pushed first.) Then `lua_pushcclosure` is called to create and push the *C function* onto the stack, with the argument `n` telling how many values will be associated with the function. `lua_pushcclosure` also pops these values from the stack.

The maximum value for `n` is 255.

When `n` is zero, this function creates a **light *C function***, which is just a pointer to the *C function*. In that case, it never raises a memory error.

### `void lua_pushcfunction (lua_State *L, lua_CFunction f);`

Pushes a *C function* onto the stack. This function is equivalent to `lua_pushcclosure` with no upvalues.

### `const char *lua_pushexternalstring (lua_State *L, const char *s, size_t len, lua_Alloc falloc, void *ud);`

Creates an *external string*, that is, a string that uses memory not managed by Lua. The pointer `s` points to the external buffer holding the string content, and `len` is the length of the string. The string should have a zero at its end, that is, the condition `s[len] == '\0'` should hold. As with any string in Lua, the length must fit in a Lua integer.

If `falloc` is different from `NULL`, that function will be called by Lua when the external buffer is no longer needed. The contents of the buffer should not change before this call. The function will be called with the given `ud`, the string `s` as the block, the length plus one (to account for the ending zero) as the old size, and 0 as the new size.

Even when using an external buffer, Lua still has to allocate a header for the string. In case of a memory-allocation error, Lua will call `falloc` before raising the error.

The function returns a pointer to the string (that is, `s`).

### `const char *lua_pushfstring (lua_State *L, const char *fmt, ...);`

Pushes onto the stack a formatted string and returns a pointer to this string (see [§constchar](/docs/c-api/#pointers-to-strings)). The result is a copy of `fmt` with each *conversion specifier* replaced by a string representation of its respective extra argument. A conversion specifier (and its corresponding extra argument) can be `%%` (inserts the character `%`), `%s` (inserts a zero-terminated string, with no size restrictions), `%f` (inserts a `lua_Number`), `%I` (inserts a `lua_Integer`), `%p` (inserts a void pointer), `%d` (inserts an `int`), `%c` (inserts an `int` as a one-byte character), and `%U` (inserts an `unsigned long` as a *UTF-8* byte sequence).

Every occurrence of `%` in the string `fmt` must form a valid conversion specifier.

### `void lua_pushglobaltable (lua_State *L);`

Pushes the *global environment* onto the stack.

### `void lua_pushinteger (lua_State *L, lua_Integer n);`

Pushes an integer with value `n` onto the stack.

### `void lua_pushlightuserdata (lua_State *L, void *p);`

Pushes a light userdata onto the stack.

Userdata represent *C values* in Lua. A **light userdata** represents a pointer, a `void*`. It is a value (like a number): you do not create it, it has no individual metatable, and it is not collected (as it was never created). A light userdata is equal to “any” light userdata with the same *C address*.

### `const char *lua_pushliteral (lua_State *L, const char *s);`

This macro is equivalent to `lua_pushstring`, but should be used only when `s` is a literal string. (Lua may optimize this case.)

### `const char *lua_pushlstring (lua_State *L, const char *s, size_t len);`

Pushes the string pointed to by `s` with size `len` onto the stack. Lua will make or reuse an internal copy of the given string, so the memory at `s` can be freed or reused immediately after the function returns. The string can contain any binary data, including *embedded zeros*.

Returns a pointer to the internal copy of the string (see [§constchar](/docs/c-api/#pointers-to-strings)).

Besides memory allocation errors, this function may raise an error if the string is too large.

### `void lua_pushnil (lua_State *L);`

Pushes a nil value onto the stack.

### `void lua_pushnumber (lua_State *L, lua_Number n);`

Pushes a float with value `n` onto the stack.

### `const char *lua_pushstring (lua_State *L, const char *s);`

Pushes the zero-terminated string pointed to by `s` onto the stack. Lua will make or reuse an internal copy of the given string, so the memory at `s` can be freed or reused immediately after the function returns.

Returns a pointer to the internal copy of the string (see [§constchar](/docs/c-api/#pointers-to-strings)).

If `s` is `NULL`, pushes `nil` and returns `NULL`.

### `int lua_pushthread (lua_State *L);`

Pushes the thread represented by `L` onto the stack. Returns 1 if this thread is the *main thread* of its state.

### `void lua_pushvalue (lua_State *L, int index);`

Pushes a copy of the element at the given index onto the stack.

### `const char *lua_pushvfstring (lua_State *L, const char *fmt, va_list argp);`

Equivalent to `lua_pushfstring`, except that it receives a `va_list` instead of a variable number of arguments, and it does not raise errors. Instead, in case of errors it pushes the error message and returns `NULL`.

### `int lua_rawequal (lua_State *L, int index1, int index2);`

Returns 1 if the two values in indices `index1` and `index2` are primitively equal (that is, equal without calling the `__eq` metamethod). Otherwise *returns 0*. Also *returns 0* if any of the indices are not valid.

### `int lua_rawget (lua_State *L, int index);`

Similar to `lua_gettable`, but does a raw access (i.e., without metamethods). The value at `index` must be a table.

### `int lua_rawgeti (lua_State *L, int index, lua_Integer n);`

Pushes onto the stack the value `t[n]`, where `t` is the table at the given index. The access is raw, that is, it does not use the `__index` metavalue.

Returns the type of the pushed value.

### `int lua_rawgetp (lua_State *L, int index, const void *p);`

Pushes onto the stack the value `t[k]`, where `t` is the table at the given index and `k` is the pointer `p` represented as a light userdata. The access is raw; that is, it does not use the `__index` metavalue.

Returns the type of the pushed value.

### `lua_Unsigned lua_rawlen (lua_State *L, int index);`

Returns the raw “length” of the value at the given index: for strings, this is the string length; for tables, this is the result of the length operator (`#`) with no metamethods; for userdata, this is the size of the block of memory allocated for the userdata. For other values, this call *returns 0*.

### `void lua_rawset (lua_State *L, int index);`

Similar to `lua_settable`, but does a raw assignment (i.e., without metamethods). The value at `index` must be a table.

### `void lua_rawseti (lua_State *L, int index, lua_Integer i);`

Does the equivalent of `t[i] = v`, where `t` is the table at the given index and `v` is the value on the top of the stack.

This function pops the value from the stack. The assignment is raw, that is, it does not use the `__newindex` metavalue.

### `void lua_rawsetp (lua_State *L, int index, const void *p);`

Does the equivalent of `t[p] = v`, where `t` is the table at the given index, `p` is encoded as a light userdata, and `v` is the value on the top of the stack.

This function pops the value from the stack. The assignment is raw, that is, it does not use the `__newindex` metavalue.

### `typedef const char * (*lua_Reader) (lua_State *L, void *data, size_t *size);`

The reader function used by `lua_load`. Every time `lua_load` needs another piece of the chunk, it calls the reader, passing along its `data` parameter. The reader must return a pointer to a block of memory with a new piece of the chunk and set `size` to the block size. The block must exist until the reader function is called again. To signal the end of the chunk, the reader must return `NULL` or set `size` to zero. The reader function may return pieces of any size greater than zero.

### `void lua_register (lua_State *L, const char *name, lua_CFunction f);`

Sets the *C function* `f` as the new value of global `name`. It is defined as a macro:

```lua
#define lua_register(L,n,f) \
       (lua_pushcfunction(L, f), lua_setglobal(L, n))
```

### `void lua_remove (lua_State *L, int index);`

Removes the element at the given valid index, shifting down the elements above this index to fill the gap. This function cannot be called with a pseudo-index, because a pseudo-index is not an actual stack position.

### `void lua_replace (lua_State *L, int index);`

Moves the top element into the given valid index without shifting any element (therefore replacing the value at that given index), and then pops the top element.

### `int lua_resume (lua_State *L, lua_State *from, int nargs, int *nresults);`

Starts and resumes a coroutine in the given thread `L`.

To start a coroutine, you push the main function plus any arguments onto the empty stack of the thread. Then you call `lua_resume`, with `nargs` being the number of arguments. The function returns when the coroutine suspends, finishes its execution, or raises an unprotected error. When it returns without errors, `*nresults` is updated and the top of the stack contains the `*nresults` values passed to `lua_yield` or returned by the body function. `lua_resume` returns `LUA_YIELD` if the coroutine yields, `LUA_OK` if the coroutine finishes its execution without errors, or an error code in case of errors (see [§statuscodes](/docs/c-api/#status-codes)). In case of errors, the error object is pushed on the top of the stack. (In that case, `nresults` is not updated, as its value would have to be 1 for the sole error object.)

To resume a suspended coroutine, you remove the `*nresults` yielded values from its stack, push the values to be passed as results from `yield`, and then call `lua_resume`.

The parameter `from` represents the coroutine that is resuming `L`. If there is no such coroutine, this parameter can be `NULL`.

### `void lua_rotate (lua_State *L, int idx, int n);`

Rotates the stack elements between the valid index `idx` and the top of the stack. The elements are rotated `n` positions in the direction of the top, for a positive `n`, or `-n` positions in the direction of the bottom, for a negative `n`. The absolute value of `n` must not be greater than the size of the slice being rotated. This function cannot be called with a pseudo-index, because a pseudo-index is not an actual stack position.

### `void lua_setallocf (lua_State *L, lua_Alloc f, void *ud);`

Changes the *allocator function* of a given state to `f` with user data `ud`.

### `void lua_setfield (lua_State *L, int index, const char *k);`

Does the equivalent of `t[k] = v`, where `t` is the value at the given index and `v` is the value on the top of the stack.

This function pops the value from the stack. As in Lua, this function may trigger a metamethod for the “newindex” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

### `void lua_setglobal (lua_State *L, const char *name);`

Pops a value from the stack and sets it as the new value of global `name`.

### `void lua_seti (lua_State *L, int index, lua_Integer n);`

Does the equivalent to `t[n] = v`, where `t` is the value at the given index and `v` is the value on the top of the stack.

This function pops the value from the stack. As in Lua, this function may trigger a metamethod for the “newindex” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

### `int lua_setiuservalue (lua_State *L, int index, int n);`

Pops a value from the stack and sets it as the new `n`-th user value associated to the full userdata at the given index. Returns 0 if the userdata does not have that value.

### `int lua_setmetatable (lua_State *L, int index);`

Pops a table or `nil` from the stack and sets that value as the new metatable for the value at the given index. (`nil` means no metatable.)

(For historical reasons, this function returns an `int`, which now is always 1.)

### `void lua_settable (lua_State *L, int index);`

Does the equivalent to `t[k] = v`, where `t` is the value at the given index, `v` is the value on the top of the stack, and `k` is the value just below the top.

This function pops both the key and the value from the stack. As in Lua, this function may trigger a metamethod for the “newindex” event (see [§metatable](/docs/basic-concepts/#metatables-and-metamethods)).

### `void lua_settop (lua_State *L, int index);`

Receives any acceptable stack index, *or 0*, and sets the stack top to this index. If the new top is greater than the old one, then the new elements are filled with `nil`. If `index` *is 0*, then all stack elements are removed.

This function can run arbitrary code when removing an index marked as to-be-closed from the stack.

### `void lua_setwarnf (lua_State *L, lua_WarnFunction f, void *ud);`

Sets the *warning function* to be used by Lua to emit warnings (see [§lua_WarnFunction](/docs/c-api/#typedef-void-lua_warnfunction-void-ud-const-char-msg-int-tocont)). The `ud` parameter sets the value `ud` passed to the warning function.

### `typedef struct lua_State lua_State;`

An opaque structure that points to a thread and indirectly (through the thread) to the whole state of a Lua interpreter. The Lua library is fully reentrant: it has no global variables. All information about a state is accessible through this structure.

A pointer to this structure must be passed as the first argument to every function in the library, except to `lua_newstate`, which creates a Lua state from scratch.

### `int lua_status (lua_State *L);`

Returns the status of the thread `L`.

The status can be `LUA_OK` for a normal thread, an error code if the thread finished the execution of a `lua_resume` with an error, or `LUA_YIELD` if the thread is suspended.

You can call functions only in threads with status `LUA_OK`. You can resume threads with status `LUA_OK` (to start a new coroutine) or `LUA_YIELD` (to resume a coroutine).

### `size_t lua_stringtonumber (lua_State *L, const char *s);`

Converts the zero-terminated string `s` to a number, pushes that number into the stack, and returns the total size of the string, that is, its length plus one. The conversion can result in an integer or a float, according to the lexical conventions of Lua (see [§lexical](/docs/the-language/#lexical-conventions)). The string may have leading and trailing whitespaces and a sign. If the string is not a valid numeral, returns 0 and pushes nothing. (Note that the result can be used as a boolean, true if the conversion succeeds.)

### `int lua_toboolean (lua_State *L, int index);`

Converts the Lua value at the given index to a *C boolean* value (*0 or 1*). Like all tests in Lua, `lua_toboolean` returns true for any Lua value different from `false` and `nil`; otherwise it returns false. (If you want to accept only actual boolean values, use `lua_isboolean` to test the value's type.)

### `lua_CFunction lua_tocfunction (lua_State *L, int index);`

Converts a value at the given index to a *C function*. That value must be a *C function*; otherwise, returns `NULL`.

### `void lua_toclose (lua_State *L, int index);`

Marks the given index in the stack as a to-be-closed slot (see [§to-be-closed](/docs/the-language/#to-be-closed-variables)). Like a to-be-closed variable in Lua, the value at that slot in the stack will be closed when it goes out of scope. Here, in the context of a C function, to go out of scope means that the running function returns to Lua, or there is an error, or the slot is removed from the stack through `lua_settop` or `lua_pop`, or there is a call to `lua_closeslot`. A slot marked as to-be-closed should not be removed from the stack by any other function in the API except `lua_settop` or `lua_pop`, unless previously deactivated by `lua_closeslot`.

This function raises an error if the value at the given slot neither has a `__close` metamethod nor is a false value.

This function should not be called for an index that is equal to or below an active to-be-closed slot.

Note that, both in case of errors and of a regular return, by the time the `__close` metamethod runs, the *C stack* was already unwound, so that any automatic *C variable* declared in the calling function (e.g., a buffer) will be out of scope.

### `lua_Integer lua_tointeger (lua_State *L, int index);`

Equivalent to `lua_tointegerx` with `isnum` equal to `NULL`.

### `lua_Integer lua_tointegerx (lua_State *L, int index, int *isnum);`

Converts the Lua value at the given index to the signed integral type `lua_Integer`. The Lua value must be an integer, or a number or string convertible to an integer (see [§coercion](/docs/the-language/#coercions-and-conversions)); otherwise, `lua_tointegerx` *returns 0*.

If `isnum` is not `NULL`, its referent is assigned a boolean value that indicates whether the operation succeeded.

### `const char *lua_tolstring (lua_State *L, int index, size_t *len);`

Converts the Lua value at the given index to a *C string*. The Lua value must be a string or a number; otherwise, the function returns `NULL`. If the value is a number, then `lua_tolstring` also *changes the actual value in the stack to a string*. (This change confuses `lua_next` when `lua_tolstring` is applied to keys during a table traversal.)

If `len` is not `NULL`, the function sets `*len` with the string length. The returned *C string* always has a zero (`\0`) after its last character, but can contain other zeros in its body.

The pointer returned by `lua_tolstring` may be invalidated by the garbage collector if the corresponding Lua value is removed from the stack (see [§constchar](/docs/c-api/#pointers-to-strings)).

This function can raise memory errors and invoke finalizers only when converting a number to a string (as then it may create a new string).

### `lua_Number lua_tonumber (lua_State *L, int index);`

Equivalent to `lua_tonumberx` with `isnum` equal to `NULL`.

### `lua_Number lua_tonumberx (lua_State *L, int index, int *isnum);`

Converts the Lua value at the given index to the *C type* `lua_Number` (see [§lua_Number](/docs/auxiliary-library/#lua_number-lual_optnumber-lua_state-l-int-arg-lua_number-d)). The Lua value must be a number or a string convertible to a number (see [§coercion](/docs/the-language/#coercions-and-conversions)); otherwise, `lua_tonumberx` *returns 0*.

If `isnum` is not `NULL`, its referent is assigned a boolean value that indicates whether the operation succeeded.

### `const void *lua_topointer (lua_State *L, int index);`

Converts the value at the given index to a generic *C pointer* (`void*`). The value can be a userdata, a table, a thread, a string, or a function; otherwise, `lua_topointer` returns `NULL`. Different objects will give different pointers. There is no way to convert the pointer back to its original value.

Typically this function is used only for hashing and debug information.

### `const char *lua_tostring (lua_State *L, int index);`

Equivalent to `lua_tolstring` with `len` equal to `NULL`.

### `lua_State *lua_tothread (lua_State *L, int index);`

Converts the value at the given index to a Lua thread (represented as `lua_State*`). This value must be a thread; otherwise, the function returns `NULL`.

### `void *lua_touserdata (lua_State *L, int index);`

If the value at the given index is a full userdata, returns its memory-block address. If the value is a light userdata, returns its value (a pointer). Otherwise, returns `NULL`.

### `int lua_type (lua_State *L, int index);`

Returns the type of the value in the given valid index, or `LUA_TNONE` for a non-valid but acceptable index. The types returned by `lua_type` are coded by the following constants defined in `lua.h`: `LUA_TNIL`, `LUA_TNUMBER`, `LUA_TBOOLEAN`, `LUA_TSTRING`, `LUA_TTABLE`, `LUA_TFUNCTION`, `LUA_TUSERDATA`, `LUA_TTHREAD`, and `LUA_TLIGHTUSERDATA`.

### `const char *lua_typename (lua_State *L, int tp);`

Returns the name of the type encoded by the value `tp`, which must be one the values returned by `lua_type`.

### `typedef ... lua_Unsigned;`

The unsigned version of `lua_Integer`.

### `int lua_upvalueindex (int i);`

Returns the pseudo-index that represents the `i`-th upvalue of the running function (see [§c-closure](/docs/c-api/#c-closures)). `i` must be in the range *[1,256]*.

### `lua_Number lua_version (lua_State *L);`

Returns the version number of this core.

### `typedef void (*lua_WarnFunction) (void *ud, const char *msg, int tocont);`

The type of *warning function*s, called by Lua to emit warnings. The first parameter is an opaque pointer set by `lua_setwarnf`. The second parameter is the warning message. The third parameter is a boolean that indicates whether the message is to be continued by the message in the next call.

See `warn` for more details about warnings.

### `void lua_warning (lua_State *L, const char *msg, int tocont);`

Emits a warning with the given message. A message in a call with `tocont` true should be continued in another call to this function.

See `warn` for more details about warnings.

### `typedef int (*lua_Writer) (lua_State *L, const void* p, size_t sz, void* ud);`

The type of the writer function used by `lua_dump`. Every time `lua_dump` produces another piece of chunk, it calls the writer, passing along the buffer to be written (`p`), its size (`sz`), and the `ud` parameter supplied to `lua_dump`.

After `lua_dump` writes its last piece, it will signal that by calling the writer function one more time, with a `NULL` buffer (and size 0).

The writer returns an error code: *0 means* no errors; any other value means an error and stops `lua_dump` from calling the writer again.

### `void lua_xmove (lua_State *from, lua_State *to, int n);`

Exchange values between different threads of the same state.

This function pops `n` values from the stack `from`, and pushes them onto the stack `to`.

### `int lua_yield (lua_State *L, int nresults);`

This function is equivalent to `lua_yieldk`, but it has no continuation (see [§continuations](/docs/c-api/#handling-yields-in-c)). Therefore, when the thread resumes, it continues the function that called the function calling `lua_yield`. To avoid surprises, this function should be called only in a tail call.

### `int lua_yieldk (lua_State *L, int nresults, lua_KContext ctx, lua_KFunction k);`

Yields a coroutine (thread).

When a *C function* calls `lua_yieldk`, the running coroutine suspends its execution, and the call to `lua_resume` that started this coroutine returns. The parameter `nresults` is the number of values from the stack that will be passed as results to `lua_resume`.

When the coroutine is resumed again, Lua calls the given *continuation function* `k` to continue the execution of the *C function* that yielded (see [§continuations](/docs/c-api/#handling-yields-in-c)). This continuation function receives the same stack from the previous function, with all the results (`nresults`) removed and replaced by the arguments passed to `lua_resume`. Moreover, the continuation function receives the value `ctx` that was passed to `lua_yieldk`.

Usually, this function does not return; when the coroutine eventually resumes, it continues executing the continuation function. However, there is one special case, which is when this function is called from inside a line or a count hook (see [§debugI](/docs/c-api/#the-debug-interface)). In that case, `lua_yieldk` should be called with no continuation (probably in the form of `lua_yield`) and no results, and the hook should return immediately after the call. Lua will yield and, when the coroutine resumes again, it will continue the normal execution of the (Lua) function that triggered the hook.

This function can raise an error if it is called from a thread with a pending C call with no continuation function (what is called a *C-call boundary*), or it is called from a thread that is not running inside a resume (typically the main thread).

## The Debug Interface

Lua has no built-in debugging facilities. Instead, it offers a special interface by means of functions and *hooks*. This interface allows the construction of different kinds of debuggers, profilers, and other tools that need “inside information” from the interpreter.

### `typedef struct lua_Debug { int event; const char *name; /* (n) */ const char *namewhat; /* (n) */ const char *what; /* (S) */ const char *source; /* (S) */ size_t srclen; /* (S) */ int currentline; /* (l) */ int linedefined; /* (S) */ int lastlinedefined; /* (S) */ unsigned char nups; /* (u) number of upvalues */ unsigned char nparams; /* (u) number of parameters */ char isvararg; /* (u) */ unsigned char extraargs; /* (t) number of extra arguments */ char istailcall; /* (t) */ int ftransfer; /* (r) index of first value transferred */ int ntransfer; /* (r) number of transferred values */ char short_src[LUA_IDSIZE]; /* (S) */ /* private part */ <other fields> } lua_Debug;`

A structure used to carry different pieces of information about a function or an activation record. `lua_getstack` fills only the private part of this structure, for later use. To fill the other fields of `lua_Debug` with useful information, you must call `lua_getinfo` with an appropriate parameter. (Specifically, to get a field, you must add the letter between parentheses in the field's comment to the parameter `what` of `lua_getinfo`.)

The fields of `lua_Debug` have the following meaning:

- **`source`**: the source of the chunk that created the function. If `source` starts with a `@`, it means that the function was defined in a file where the file name follows the `@`. If `source` starts with a `=`, the remainder of its contents describes the source in a user-dependent manner. Otherwise, the function was defined in a string where `source` is that string.

- **`srclen`**: the length of the string `source`.

- **`short_src`**: a “printable” version of `source`, to be used in error messages.

- **`linedefined`**: the line number where the definition of the function starts.

- **`lastlinedefined`**: the line number where the definition of the function ends.

- **`what`**: the string `"Lua"` if the function is a Lua function, `"C"` if it is a *C function*, `"main"` if it is the main part of a chunk.

- **`currentline`**: the current line where the given function is executing. When no line information is available, `currentline` is set to `-1`.

- **`name`**: a reasonable name for the given function. Because functions in Lua are first-class values, they do not have a fixed name: some functions can be the value of multiple global variables, while others can be stored only in a table field. The `lua_getinfo` function checks how the function was called to find a suitable name. If it cannot find a name, then `name` is set to `NULL`.

- **`namewhat`**: explains the `name` field. The value of `namewhat` can be `"global"`, `"local"`, `"upvalue"`, `"field"`, `""` (the empty string), plus some other options, according to how the function was called. (Lua uses the empty string when no other option seems to apply.)

- **`istailcall`**: true if this function invocation was called by a tail call. In this case, the caller of this level is not in the stack.

- **`extraargs`**: The number of extra arguments added by the call to functions called through `__call` metamethods. (Each `__call` metavalue adds a single extra argument, the object being called, but there may be a chain of `__call` metavalues.)

- **`nups`**: the number of upvalues of the function.

- **`nparams`**: the number of parameters of the function (always *0 for* *C functions*).

- **`isvararg`**: true if the function is a variadic function (always true for *C functions*).

- **`ftransfer`**: the index in the stack of the first value being “transferred”, that is, parameters in a call or return values in a return. (The other values are in consecutive indices.) Using this index, you can access and modify these values through `lua_getlocal` and `lua_setlocal`. This field is only meaningful during a call hook, denoting the first parameter, or a return hook, denoting the first value being returned. (For call hooks, this value is always 1.)

- **`ntransfer`**: The number of values being transferred (see previous item). (For calls of Lua functions, this value is always equal to `nparams`.)

### `lua_Hook lua_gethook (lua_State *L);`

Returns the current hook function.

### `int lua_gethookcount (lua_State *L);`

Returns the current hook count.

### `int lua_gethookmask (lua_State *L);`

Returns the current hook mask.

### `int lua_getinfo (lua_State *L, const char *what, lua_Debug *ar);`

Gets information about a specific function or function invocation.

To get information about a function invocation, the parameter `ar` must be a valid activation record that was filled by a previous call to `lua_getstack` or given as argument to a hook (see [§lua_Hook](/docs/c-api/#typedef-void-lua_hook-lua_state-l-lua_debug-ar)).

To get information about a function, you push it onto the stack and start the `what` string with the character `>`. (In that case, `lua_getinfo` pops the function from the top of the stack.) For instance, to know in which line a function `f` was defined, you can write the following code:

```lua
lua_Debug ar;
lua_getglobal(L, "f");  /* get global 'f' */
lua_getinfo(L, ">S", &ar);
printf("%d\n", ar.linedefined);
```

Each character in the string `what` selects some fields of the structure `ar` to be filled or a value to be pushed on the stack. (These characters are also documented in the declaration of the structure `lua_Debug`, between parentheses in the comments following each field.)

- **`f`**: pushes onto the stack the function that is running at the given level;

- **`l`**: fills in the field `currentline`;

- **`n`**: fills in the fields `name` and `namewhat`;

- **`r`**: fills in the fields `ftransfer` and `ntransfer`;

- **`S`**: fills in the fields `source`, `srclen`, `short_src`, `linedefined`, `lastlinedefined`, and `what`;

- **`t`**: fills in the fields `istailcall` and `extraargs`;

- **`u`**: fills in the fields `nups`, `nparams`, and `isvararg`;

- **`L`**: pushes onto the stack a table whose indices are the lines on the function with some associated code, that is, the lines where you can put a break point. (Lines with no code include empty lines and comments.) If this option is given together with option `f`, its table is pushed after the function. This is the only option that can raise a memory error.

This function returns 0 to signal an invalid option in `what`; even then the valid options are handled correctly.

### `const char *lua_getlocal (lua_State *L, const lua_Debug *ar, int n);`

Gets information about a local variable or a temporary value of a given activation record or a given function.

In the first case, the parameter `ar` must be a valid activation record that was filled by a previous call to `lua_getstack` or given as argument to a hook (see [§lua_Hook](/docs/c-api/#typedef-void-lua_hook-lua_state-l-lua_debug-ar)). The index `n` selects which local variable to inspect; see `debug.getlocal` for details about variable indices and names.

`lua_getlocal` pushes the variable's value onto the stack and returns its name.

In the second case, `ar` must be `NULL` and the function to be inspected must be on the top of the stack. In this case, only parameters of Lua functions are visible (as there is no information about what variables are active) and no values are pushed onto the stack.

Returns `NULL` (and pushes nothing) when the index is greater than the number of active local variables.

### `int lua_getstack (lua_State *L, int level, lua_Debug *ar);`

Gets information about the interpreter runtime stack.

This function fills parts of a `lua_Debug` structure with an identification of the *activation record* of the function executing at a given level. *Level 0* is the current running function, whereas level *n+1* is the function that has called level *n* (except for tail calls, which do not count in the stack). When called with a level greater than the stack depth, `lua_getstack` returns 0; otherwise it returns 1.

### `const char *lua_getupvalue (lua_State *L, int funcindex, int n);`

Gets information about the `n`-th upvalue of the closure at index `funcindex`. It pushes the upvalue's value onto the stack and returns its name. Returns `NULL` (and pushes nothing) when the index `n` is greater than the number of upvalues.

See `debug.getupvalue` for more information about upvalues.

### `typedef void (*lua_Hook) (lua_State *L, lua_Debug *ar);`

Type for debugging hook functions.

Whenever a hook is called, its `ar` argument has its field `event` set to the specific event that triggered the hook. Lua identifies these events with the following constants: `LUA_HOOKCALL`, `LUA_HOOKRET`, `LUA_HOOKTAILCALL`, `LUA_HOOKLINE`, and `LUA_HOOKCOUNT`. Moreover, for line events, the field `currentline` is also set. To get the value of any other field in `ar`, the hook must call `lua_getinfo`.

For call events, `event` can be `LUA_HOOKCALL`, the normal value, or `LUA_HOOKTAILCALL`, for a tail call; in this case, there will be no corresponding return event.

While Lua is running a hook, it disables other calls to hooks. Therefore, if a hook calls back Lua to execute a function or a chunk, this execution occurs without any calls to hooks.

Hook functions cannot have continuations, that is, they cannot call `lua_yieldk`, `lua_pcallk`, or `lua_callk` with a non-null `k`.

Hook functions can yield under the following conditions: Only count and line events can yield; to yield, a hook function must finish its execution calling `lua_yield` with `nresults` equal to zero (that is, with no values).

### `void lua_sethook (lua_State *L, lua_Hook f, int mask, int count);`

Sets the debugging hook function.

Argument `f` is the hook function. `mask` specifies on which events the hook will be called: it is formed by a bitwise OR of the constants `LUA_MASKCALL`, `LUA_MASKRET`, `LUA_MASKLINE`, and `LUA_MASKCOUNT`. The `count` argument is only meaningful when the mask includes `LUA_MASKCOUNT`. For each event, the hook is called as explained below:

- **The call hook**: is called when the interpreter calls a function. The hook is called just after Lua enters the new function.

- **The return hook**: is called when the interpreter returns from a function. The hook is called just before Lua leaves the function.

- **The line hook**: is called when the interpreter is about to start the execution of a new line of code, or when it jumps back in the code (even to the same line). This event only happens while Lua is executing a Lua function.

- **The count hook**: is called after the interpreter executes every `count` instructions. This event only happens while Lua is executing a Lua function.

Hooks are disabled by setting `mask` to zero.

### `const char *lua_setlocal (lua_State *L, const lua_Debug *ar, int n);`

Sets the value of a local variable of a given activation record. It assigns the value on the top of the stack to the variable and returns its name. It also pops the value from the stack.

Returns `NULL` (and pops nothing) when the index is greater than the number of active local variables.

Parameters `ar` and `n` are as in the function `lua_getlocal`, except that `ar` cannot be `NULL`, as `lua_setlocal` only operates on activation records.

### `const char *lua_setupvalue (lua_State *L, int funcindex, int n);`

Sets the value of a closure's upvalue. It assigns the value on the top of the stack to the upvalue and returns its name. It also pops the value from the stack.

Returns `NULL` (and pops nothing) when the index `n` is greater than the number of upvalues.

Parameters `funcindex` and `n` are as in the function `lua_getupvalue`.

### `void *lua_upvalueid (lua_State *L, int funcindex, int n);`

Returns a unique identifier for the upvalue numbered `n` from the closure at index `funcindex`.

These unique identifiers allow a program to check whether different closures share upvalues. Lua closures that share an upvalue (that is, that access a same external local variable) will return identical ids for those upvalue indices.

Parameters `funcindex` and `n` are as in the function `lua_getupvalue`, but `n` cannot be greater than the number of upvalues.

### `void lua_upvaluejoin (lua_State *L, int funcindex1, int n1, int funcindex2, int n2);`

Make the `n1`-th upvalue of the Lua closure at index `funcindex1` refer to the `n2`-th upvalue of the Lua closure at index `funcindex2`.
