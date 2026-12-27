// Query the event loop of an already mapped Xwayland client owned by the benchmark.
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <stdlib.h>
#include <unistd.h>
#include <time.h>
#include <stdio.h>

static Display *dpy;
static int ignored(Display *d, XErrorEvent *event) {
    (void)d;
    (void)event;  // A splash can disappear between the list and attribute queries.
    return 0;
}
static unsigned long *property(Window w, Atom key, Atom expected, unsigned long *n) {
    unsigned char *data = NULL;
    unsigned long rest;
    int width;
    Atom type;
    *n = 0;
    if (XGetWindowProperty(dpy, w, key, 0, 1024, False, expected, &type,
                           &width, n, &rest, &data) == Success &&
        width == 32 && type == expected) return (unsigned long *)data;
    XFree(data);
    *n = 0;
    return NULL;
}
int main(int argc, char **argv) {
    if (argc != 2 || getuid() == 0) return 2;
    unsigned long pid = strtoul(argv[1], NULL, 10);
    dpy = XOpenDisplay(NULL);
    if (!dpy || !pid) return 2;
    alarm(15);
    XSetErrorHandler(ignored);
    Window root = DefaultRootWindow(dpy);
    XSelectInput(dpy, root, SubstructureNotifyMask);
    Atom list = XInternAtom(dpy, "_NET_CLIENT_LIST", False);
    Atom owner = XInternAtom(dpy, "_NET_WM_PID", False);
    Atom protocols = XInternAtom(dpy, "WM_PROTOCOLS", False);
    Atom ping = XInternAtom(dpy, "_NET_WM_PING", False);
    Atom kind = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE", False);
    Atom normal = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_NORMAL", False);
    Window target = None;
    while (!target) {
        unsigned long count;
        Window *all = property(root, list, XA_WINDOW, &count);
        for (unsigned long i = 0; i < count; i++) {
            unsigned long n;
            unsigned long *ids = property(all[i], owner, XA_CARDINAL, &n);
            int ours = n && ids[0] == pid;
            XFree(ids);
            if (!ours) continue;
            XWindowAttributes attr;
            if (!XGetWindowAttributes(dpy, all[i], &attr) || attr.map_state != IsViewable) continue;
            Atom *types = property(all[i], kind, XA_ATOM, &n);
            int match = n == 0 || types[0] == normal;
            XFree(types);
            if (match) { target = all[i]; break; }
        }
        XFree(all);
        if (!target) usleep(10000);
    }
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    long token = (now.tv_sec * 1000 + now.tv_nsec / 1000000) & 0x7fffffff;
    XEvent msg = {0};
    msg.xclient.type = ClientMessage;
    msg.xclient.window = target;
    msg.xclient.message_type = protocols;
    msg.xclient.format = 32;
    msg.xclient.data.l[0] = ping;
    msg.xclient.data.l[1] = token;
    msg.xclient.data.l[2] = target;
    XSendEvent(dpy, target, False, NoEventMask, &msg);
    for (;;) {
        XEvent e;
        XNextEvent(dpy, &e);
        if (e.type == ClientMessage && e.xclient.window == root &&
            e.xclient.message_type == protocols && (Atom)e.xclient.data.l[0] == ping &&
            e.xclient.data.l[1] == token && (Window)e.xclient.data.l[2] == target) {
            msg.xclient.data.l[0] = XInternAtom(dpy, "WM_DELETE_WINDOW", False);
            msg.xclient.data.l[1] = CurrentTime;
            XSendEvent(dpy, target, False, NoEventMask, &msg);
            XCloseDisplay(dpy);
            return 0;
        }
    }
}
