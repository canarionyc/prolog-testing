% Local SWISH IDE launcher for c:\dev\prolog-testing
% Keeps C:/repos/swish-master completely unmodified by pointing SWISH to:
%   - runtime data/ inside this workspace (c:\dev\prolog-testing\data)
%   - additional example folders merged alongside SWISH built-in examples
%   - ssCASP web plugin (collapsible proof trees via sscasp.js / sscasp.css)
%
% Usage (run from c:\dev\prolog-testing):
%   swipl scripts/start_swish.pl
%   swipl scripts/start_swish.pl --port=3050 --no-browser

:- use_module(library(main)).
:- use_module(library(option)).
:- use_module(library(http/thread_httpd)).
:- use_module(library(http/http_dispatch)).

:- multifile
    user:file_search_path/2,
    swish_config:config/2,
    swish_config:web_plugin/1.

% Point SWISH to the unmodified third-party repo.
:- asserta(user:file_search_path(swish, 'C:/repos/swish-master')).

% Merge workspace folders into the SWISH Examples menu (keeps built-in examples).
user:file_search_path(example, 'C:/dev/prolog-testing/tutorial/rules').
user:file_search_path(example, 'C:/dev/prolog-testing/examples').
user:file_search_path(css,     'C:/dev/prolog-testing/scripts').
user:file_search_path(path,    'C:/Graphviz-14.1.5-win64/bin').

% Allow `:- include(example('...')).` so separate *_queries.pl files import pure rules.
swish_config:config(include_alias, example).

% Load SWISH in local IDE mode (read/write project files, no web sandbox).
:- use_module(swish(ide)).

% Enable s(CASP) / ssCASP rendering plugin without copying into swish-master.
:- use_module(swish('config-available/scasp')).

% Fix hardcoded black/blue s(CASP) text colors in SWISH dark mode.
swish_config:web_plugin(
    json{ name: scasp_dark_theme,
          css:  root('css/swish_sscasp_theme.css')
        }).

% Redirect http://localhost:PORT/ straight to http://localhost:PORT/swish/
:- http_handler(root(.), http_redirect(see_other, swish(.)), []).

:- initialization(main, main).

main(Argv) :-
    set_prolog_flag(toplevel_goal, prolog),
    argv_options(Argv, _, Options),
    option(port(Port), Options, 3050),
    option(no_browser(NoBrowser), Options, false),
    (   NoBrowser == true
    ->  http_server(http_dispatch, [port(localhost:Port), workers(16)])
    ;   swish(localhost:Port)
    ).

opt_type(port,       port,       natural).
opt_type(p,          port,       natural).
opt_type(no_browser, no_browser, boolean).

opt_help(port,       "TCP port to bind on localhost (default 3050)").
opt_help(no_browser, "Start server without opening a browser window").

opt_meta(port, 'PORT').
