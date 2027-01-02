// second.cpp — the references of refs.py once more, by another way: MPFR with 5,000 digits where a root or a sine is in it,
// GMP's fractions where all is one. Written from the documentation and the sources, not from refs.py; where a quantity can
// be derived in two ways, this takes the other one: a formula in place of a simulation, Gram and Schmidt in place of cross
// products, sums of angles in place of products.
//
//     second < cases      a line "name kind:bits ..." for each case; prints its results as fractions "n/d" in base 16
//
// Numbers are decoded by the machine itself, from the bits to a float, and mpfr_set_flt and mpfr_set_d take that exactly.
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <functional>
#include <gmpxx.h>
#include <iostream>
#include <map>
#include <mpfr.h>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>

// A decimal as the fraction it is.
static mpq_class decimal(std::string s) {
    std::string e;
    size_t x = s.find_first_of("eE");
    if (x != std::string::npos) { e = s.substr(x + 1); s = s.substr(0, x); }
    size_t dot = s.find('.');
    long shift = 0;
    if (dot != std::string::npos) { shift = long(s.size() - dot - 1); s.erase(dot, 1); }
    if (!e.empty()) shift -= std::stol(e);
    mpz_class n(s, 10), ten;
    mpz_ui_pow_ui(ten.get_mpz_t(), 10, (unsigned long)std::labs(shift));
    mpq_class q = shift >= 0 ? mpq_class(n, ten) : mpq_class(mpz_class(n * ten));
    q.canonicalize();
    return q;
}

// A number of MPFR with operators. 16,400 bits hold every sum and product of a few f64s exactly, and the rest to 5,000 digits.
struct R {
    mpfr_t v;
    static const int bits = 16400;
    R() { mpfr_init2(v, bits); mpfr_set_zero(v, 1); }
    R(const R &o) : R() { mpfr_set(v, o.v, MPFR_RNDN); }
    R(long n) : R() { mpfr_set_si(v, n, MPFR_RNDN); }
    R(int n) : R(long(n)) {}
    R(const mpq_class &q) : R() { mpfr_set_q(v, q.get_mpq_t(), MPFR_RNDN); }
    explicit R(const char *text) : R(decimal(text)) {}
    ~R() { mpfr_clear(v); }
    R &operator=(const R &o) { mpfr_set(v, o.v, MPFR_RNDN); return *this; }
};
#define OP(sign, f) static R operator sign(const R &a, const R &b) { R r; f(r.v, a.v, b.v, MPFR_RNDN); return r; }
OP(+, mpfr_add) OP(-, mpfr_sub) OP(*, mpfr_mul) OP(/, mpfr_div)
static R operator-(const R &a) { R r; mpfr_neg(r.v, a.v, MPFR_RNDN); return r; }
static bool operator<(const R &a, const R &b) { return mpfr_less_p(a.v, b.v); }
static bool operator<=(const R &a, const R &b) { return mpfr_lessequal_p(a.v, b.v); }
#define FN(name, f) static R name(const R &a) { R r; f(r.v, a.v, MPFR_RNDN); return r; }
FN(Sin, mpfr_sin) FN(Cos, mpfr_cos) FN(Tan, mpfr_tan) FN(Sqrt, mpfr_sqrt) FN(Exp, mpfr_exp) FN(Expm1, mpfr_expm1) FN(Exp2, mpfr_exp2) FN(Exp10, mpfr_exp10) FN(Ln, mpfr_log)
static R Pow(const R &a, const R &b) { R r; mpfr_pow(r.v, a.v, b.v, MPFR_RNDN); return r; }
static R Pi() { R r; mpfr_const_pi(r.v, MPFR_RNDN); return r; }
static bool zero(const R &a) { return mpfr_zero_p(a.v); }

typedef mpq_class Q;
typedef std::vector<R> V;

// One argument: the same number as MPFR's and as a fraction.
struct Arg { R r; Q q; long i; std::string s; };
typedef std::vector<Arg> Args;
struct Out {
    std::ostringstream s;
    void operator()(const Q &q) { Q c = q; c.canonicalize(); s << c.get_str(16) << ' '; }
    void operator()(const R &x) {
        if (zero(x)) { s << "0 "; return; }
        mpz_class m;
        long e = mpfr_get_z_2exp(m.get_mpz_t(), x.v);
        Q q = m;
        if (e >= 0) mpq_mul_2exp(q.get_mpq_t(), q.get_mpq_t(), e); else mpq_div_2exp(q.get_mpq_t(), q.get_mpq_t(), -e);
        s << q.get_str(16) << ' ';
    }
    void i(long n) { s << Q(n).get_str(16) << ' '; }
};

static V three(const Args &a, size_t at) { return {a[at].r, a[at + 1].r, a[at + 2].r}; }
static R dot(const V &a, const V &b) { R s; for (size_t i = 0; i < a.size(); i++) s = s + a[i] * b[i]; return s; }
static V along(const V &a, const R &k) { V o; for (auto &x : a) o.push_back(x * k); return o; }
static V minus(const V &a, const V &b) { V o; for (size_t i = 0; i < a.size(); i++) o.push_back(a[i] - b[i]); return o; }
static V unit(const V &a) { return along(a, R(1) / Sqrt(dot(a, a))); }
static Q most(const Q &a, const Q &b) { return a > b ? a : b; }
static Q least(const Q &a, const Q &b) { return a < b ? a : b; }
static Q dec(const char *n, const char *d) { Q q{mpz_class(n), mpz_class(d)}; q.canonicalize(); return q; }
static Q floor(const Q &q) { mpz_class f; mpz_fdiv_q(f.get_mpz_t(), q.get_num_mpz_t(), q.get_den_mpz_t()); return Q(f); }

// Matrices by rows here, m[row][column]; printed by columns as kiran keeps them.
typedef std::vector<V> M;
static void print(const M &m, Out &out) { for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) out(m[r][c]); }
static M operator*(const M &a, const M &b) {
    M o(4, V(4));
    for (int r = 0; r < 4; r++) for (int c = 0; c < 4; c++) for (int k = 0; k < 4; k++) o[r][c] = o[r][c] + a[r][k] * b[k][c];
    return o;
}

// The view: what of `up` is upright to the view direction is the camera's up, and right completes a right-handed set.
static M view(const V &p, const V &target, const V &up) {
    V f = minus(target, p);
    if (zero(f[0]) && zero(f[1]) && zero(f[2])) f = {R(0), R(0), R(-1)};
    R ff = dot(f, f);
    V above = minus(along(up, ff), along(f, dot(up, f)));  // Gram and Schmidt, times |f|², so that 0 stays 0
    f = unit(f);
    if (zero(above[0]) && zero(above[1]) && zero(above[2])) {
        // Duff and others, 2017, with their b2: (b, s + y²·a, -y).
        R s = mpfr_signbit(f[2].v) && !zero(f[2]) ? R(-1) : R(1);
        R a = R(-1) / (s + f[2]);
        above = {f[0] * f[1] * a, s + f[1] * f[1] * a, -f[1]};
        above = minus(above, along(f, dot(above, f)));
    }
    above = unit(above);
    V right = {f[1] * above[2] - f[2] * above[1], f[2] * above[0] - f[0] * above[2], f[0] * above[1] - f[1] * above[0]};
    M m(4, V(4));
    for (int c = 0; c < 3; c++) { m[0][c] = right[c]; m[1][c] = above[c]; m[2][c] = -f[c]; }
    // The camera itself is seen at the origin.
    for (int r = 0; r < 3; r++) m[r][3] = -(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2]);
    m[3][3] = R(1);
    return m;
}
// The projection from what it has to do: the top of the near plane goes to 1, and depths near and far go to 0 and 1.
static M perspective(const R &fov, const R &aspect, const R &near, const R &far) {
    M m(4, V(4));
    R top = near * Tan(fov / R(2)), right = top * aspect;
    m[0][0] = near / right;
    m[1][1] = near / top;
    m[2][2] = -far / (far - near);
    m[2][3] = -(far * near) / (far - near);
    m[3][2] = R(-1);
    return m;
}
// A place as a camera's matrix has it: x, y, depth, and what they are to be divided by. The camera, its lens and a size are the first 15.
static V shown(const Args &a, size_t k) {
    M m = perspective(a[9].r, a[10].r, a[11].r, a[12].r) * view(three(a, 0), three(a, 3), three(a, 6));
    V o(4);
    for (int r = 0; r < 4; r++) o[r] = m[r][0] * a[k].r + m[r][1] * a[k + 1].r + m[r][2] * a[k + 2].r + m[r][3];
    return o;
}
// The way from the camera through the pixel at 15: out of the middle of the near plane's picture, turned into the world.
static V through(const Args &a) {
    M m = view(three(a, 0), three(a, 3), three(a, 6));
    R top = Tan(a[9].r / R(2)), x = (a[15].r * R(2) / a[13].r - R(1)) * top * a[10].r, y = (R(1) - a[16].r * R(2) / a[14].r) * top;
    V o(3);
    for (int i = 0; i < 3; i++) o[i] = m[0][i] * x + m[1][i] * y - m[2][i];
    return unit(o);
}
static M placed(const Args &a, size_t k) {
    // I + 2w·[v] + 2·[v]², where [v] is the matrix of "v cross": Euler and Rodrigues, for a quaternion of any length.
    R x = a[k + 3].r, y = a[k + 4].r, z = a[k + 5].r, w = a[k + 6].r, o;
    M c = {{o, -z, y}, {z, o, -x}, {-y, x, o}}, m(4, V(4));
    for (int r = 0; r < 3; r++) {
        for (int j = 0; j < 3; j++) {
            R two = R(2) * w * c[r][j];
            for (int n = 0; n < 3; n++) two = two + R(2) * c[r][n] * c[n][j];
            m[r][j] = (R(r == j) + two) * a[k + j].r;
        }
        m[r][3] = a[k + 7 + r].r;
    }
    m[3][3] = R(1);
    return m;
}
// Whether a box reaches over each of the six planes: the corner that lies farthest along a plane's own direction decides.
static long seen(const M &m, const V &low, const V &high) {
    for (int k = 0; k < 6; k++) {
        V plane;
        for (int c = 0; c < 4; c++) {
            const R &w = m[3][c], &x = m[k / 2][c];
            plane.push_back(k == 4 ? x : k % 2 == 0 ? w + x : w - x);
        }
        R far = plane[3];
        for (int i = 0; i < 3; i++) far = far + (R(0) < plane[i] ? plane[i] * high[i] : plane[i] * low[i]);
        if (far < R(0)) return 0;
    }
    return 1;
}

// The nearest f32 and f64 by MPFR's own rounding, as their bits. What is 0 has no sign, and what is rounded to 0 keeps its own.
static void nearest(const R &x, Out &out) {
    float f = zero(x) ? 0.0f : mpfr_get_flt(x.v, MPFR_RNDN);
    double d = zero(x) ? 0.0 : mpfr_get_d(x.v, MPFR_RNDN);
    uint32_t a;
    int64_t b;
    std::memcpy(&a, &f, 4);
    std::memcpy(&b, &d, 8);
    out.i(long(a));
    out.i(long(b));
}
static R all(const Args &a, size_t from, size_t step = 1) { R s; for (size_t k = a.size(); k > from; k -= step) s = s + a[k - 1].r; return s; }

// The quaternion of a turn around an axis: MPFR's sine and cosine of so many parts of 720, and the axis's length as in a plane, twice.
static void around(const Args &a, Out &out) {
    R far, s, c;
    mpfr_hypot(far.v, a[0].r.v, a[1].r.v, MPFR_RNDN);
    mpfr_hypot(far.v, far.v, a[2].r.v, MPFR_RNDN);
    mpfr_sinu(s.v, a[3].r.v, 720, MPFR_RNDN);
    mpfr_cosu(c.v, a[3].r.v, 720, MPFR_RNDN);
    for (int k = 0; k < 3; k++) out(s * a[k].r / far);
    out(c);
}

// Where the turn of a quaternion brings v: v + 2(w·(u × v) + u × (u × v)) / (|u|² + w²).
static V swung(const V &v, const V &u, const R &w) {
    auto cross = [](const V &a, const V &b) { return V{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]}; };
    if (zero(u[0]) && zero(u[1]) && zero(u[2])) return v;
    V once = cross(u, v), twice = cross(u, once), o;
    R n = dot(u, u) + w * w;
    for (int k = 0; k < 3; k++) o.push_back(v[k] + R(2) * (w * once[k] + twice[k]) / n);
    return o;
}
// Whether x is no more than what rounding leaves of numbers of this size.
static bool gone(const R &x, const R &size) { R a, b; mpfr_abs(a.v, x.v, MPFR_RNDN); mpfr_mul_2si(b.v, size.v, -16000, MPFR_RNDN); return a <= b; }

// Each axis of an entity of a scene goes its own way up, as a vector that every parent stretches, turns and lets go on.
struct Climbed { V at; std::vector<V> axis; bool other[3]; V size; };
static Climbed climbed(const Args &a) {
    Climbed o{three(a, 0), std::vector<V>(3, V(3)), {}, {}};
    V u = three(a, 3);
    R s, c, far = Sqrt(dot(u, u));
    mpfr_sinu(s.v, a[6].r.v, 720, MPFR_RNDN);
    mpfr_cosu(c.v, a[6].r.v, 720, MPFR_RNDN);
    for (int k = 0; k < 3; k++) {
        o.axis[k][k] = a[7 + k].r;
        o.other[k] = a[7 + k].q < 0;
        if (!zero(far)) o.axis[k] = swung(o.axis[k], along(u, s / far), c);
    }
    for (size_t p = 10; p < a.size(); p += 10) {
        auto up = [&](V v) { for (int k = 0; k < 3; k++) v[k] = v[k] * a[p + k].r; return swung(v, three(a, p + 3), a[p + 6].r); };
        o.at = up(o.at);
        for (int k = 0; k < 3; k++) { o.at[k] = o.at[k] + a[p + 7 + k].r; o.axis[k] = up(o.axis[k]); o.other[k] ^= a[p + k].q < 0; }
    }
    for (auto &v : o.axis) o.size.push_back(Sqrt(dot(v, v)));
    return o;
}
// The three axes after a turn, without any size: from the leaf up, each mirror along the way pulled out to the right of all turns.
static std::vector<V> turned_axes(const Args &a) {
    V u = three(a, 3);
    R s, c, far = Sqrt(dot(u, u));
    mpfr_sinu(s.v, a[6].r.v, 720, MPFR_RNDN);
    mpfr_cosu(c.v, a[6].r.v, 720, MPFR_RNDN);
    std::vector<V> axis(3, V(3));
    for (int k = 0; k < 3; k++) { axis[k][k] = R(1); if (!zero(far)) axis[k] = swung(axis[k], along(u, s / far), c); }
    for (size_t p = 10; p < a.size(); p += 10)
        for (int k = 0; k < 3; k++) {
            for (int i = 0; i < 3; i++) if ((a[p + i].q < 0) != (a[p + k].q < 0)) axis[k][i] = -axis[k][i];     // the mirror on both sides
            axis[k] = swung(axis[k], three(a, p + 3), a[p + 6].r);
        }
    return axis;
}

// Somebody who isn't turned, in the middle of what it hangs on from argument `from` on.
static Climbed under(const Args &a, size_t from) {
    Args b(10);
    for (size_t k = 0; k < 10; k++) { b[k].q = Q(k < 7 ? 0 : 1); b[k].r = R(b[k].q); b[k].i = 0; }
    b.insert(b.end(), a.begin() + long(from), a.end());
    return climbed(b);
}
// The x with m·x = to, by Gauss's elimination with the largest pivot; m[row][column]. Returns false when there is no such one.
static bool eliminated(std::vector<V> m, V to, V &x) {
    size_t n = to.size();
    for (size_t c = 0; c < n; c++) {
        size_t top = c;
        R size;
        auto far = [](const R &v) { R o; mpfr_abs(o.v, v.v, MPFR_RNDN); return o; };
        for (size_t r = c; r < n; r++) if (far(m[top][c]) < far(m[r][c])) top = r;
        for (auto &row : m) for (auto &v : row) size = size + far(v);
        if (gone(m[top][c], size)) return false;
        std::swap(m[c], m[top]); std::swap(to[c], to[top]);
        for (size_t r = 0; r < n; r++) {
            if (r == c) continue;
            R by = m[r][c] / m[c][c];
            for (size_t k = c; k < n; k++) m[r][k] = m[r][k] - by * m[c][k];
            R less = by * to[c], rest = to[r] - less;
            to[r] = gone(rest, far(less)) ? R(0) : rest;
        }
    }
    x = V(n);
    for (size_t k = 0; k < n; k++) x[k] = to[k] / m[k][k];
    return true;
}
// Where a place is for somebody who hangs there: on a card only its x and y, and on a line nowhere.
static V seen_there(const V &place, const Climbed &up) {
    std::vector<V> m(3, V(3));
    bool card = true;
    for (int r = 0; r < 3; r++) for (int c = 0; c < 3; c++) { m[r][c] = up.axis[c][r]; if (c == 2) card = card && zero(m[r][c]); }
    V to = minus(place, up.at), x;
    if (card) m[2][2] = R(1);
    if (!eliminated(m, to, x)) return V(3);
    if (card) x[2] = R(0);
    return x;
}
static V part_way(const Args &a, size_t from, size_t to, const R &part, size_t n) {
    V o;
    for (size_t k = 0; k < n; k++) o.push_back((R(1) - part) * a[from + k].r + part * a[to + k].r);
    return o;
}

static R sigma() { return R(dec("5670374419", "100000000000000000")); }      // Stefan and Boltzmann's, CODATA 2018
// Something with a temperature that melts and boils, by all the heat that it holds above 0 K. That says how hot and what it is,
// but for where it stands at a point exactly; there it matters which way it went last.
struct Held {
    R c[3], at[4], base, tm, tb, h;                  // at: all solid, all molten, about to boil, all steam
    bool melts, boils;
    long phase; int stands = 0;
    Held(const Args &a, size_t k) : tm(a[k + 5].r), tb(a[k + 7].r), melts(!zero(tm)), boils(!zero(tb)), phase(a[k + 9].i) {
        R m = a[k + 4].r, t = a[k].r;
        for (int i = 0; i < 3; i++) c[i] = a[k + 1 + i].r * m;
        if (melts) { at[0] = c[0] * tm; at[1] = at[0] + m * a[k + 6].r; base = tm; }
        at[2] = at[1] + c[1] * (tb - base); at[3] = at[2] + m * a[k + 8].r;
        h = phase == 0 ? c[0] * t : phase == 1 ? at[1] + c[1] * (t - base) : boils ? at[3] + c[2] * (t - tb) : c[2] * t;
        if ((phase == 0 && melts && at[0] < h) || (phase == 1 && boils && at[2] < h)) moved(true);
        else if ((phase == 1 && melts && h < at[1]) || (phase == 2 && boils && h < at[3])) moved(false);
    }
    void moved(bool up) {
        stands = 0;
        if (melts && (up ? h < at[1] && at[0] <= h : h <= at[1] && at[0] < h)) { stands = 1; phase = phase == 0 ? 0 : 1; }
        else if (boils && (up ? h < at[3] && at[2] <= h : h <= at[3] && at[2] < h)) { stands = 2; phase = phase == 2 ? 2 : 1; }
        else if (melts && h <= at[0]) phase = 0;
        else if (boils) phase = h <= at[2] ? 1 : 2;
        else if (melts) phase = 1;
    }
    void give(const R &q) {
        if (zero(q)) return;
        h = h + q;
        if (h < R(0)) h = R(0);
        moved(R(0) < q);
    }
    R kelvin() const { return stands ? stands == 1 ? tm : tb : phase == 0 ? h / c[0] : phase == 1 ? base + (h - at[1]) / c[1] : boils ? tb + (h - at[3]) / c[2] : h / c[2]; }
    // How far up or down the heat is where it changes next, and whether there is such a place.
    bool ahead(bool up, R &to) const {
        for (int i = 0; i < 4; i++) {
            int k = up ? i : 3 - i;
            if (!(k < 2 ? melts : boils)) continue;
            int state = stands ? 2 * stands - 1 : 2 * int(phase);      // 0 solid, 1 melts, 2 liquid, 3 boils, 4 steam
            if (k == (up ? state : state - 1)) { to = at[k]; return true; }
        }
        return false;
    }
    void change(bool up, const R &to) {
        h = to;
        if (stands) { phase = up ? stands : stands - 1; stands = 0; } else stands = int(phase) + up;
    }
    void says(Out &out) const {
        out(kelvin());
        out(stands ? (h - at[2 * stands - 2]) / (at[2 * stands - 1] - at[2 * stands - 2]) : R(0));
        out.i(stands); out.i(phase);
    }
};
// Heat between the two, from change to change. Both come to their mean, or to the air when there is no b.
static void flow(Held &a, Held *b, const R &air, const std::function<R()> &way, R time) {
    while (R(0) < time) {
        R ta = a.kelvin(), tb = b ? b->kelvin() : air;
        if (zero(ta - tb)) return;
        bool up = ta < tb;
        R ease = (a.stands ? R(0) : R(1) / a.c[a.phase]) + (!b || b->stands ? R(0) : R(1) / b->c[b->phase]);
        if (zero(way())) return;
        R rate = way() * (tb - ta), pace = way() * ease, x = pace * time;     // W, and how much of the difference goes in a second
        R flows = zero(ease) ? rate * time : R(600) <= x ? rate / pace : R(0) - rate / pace * Expm1(-x);
        R to_a, to_b, need; int who = 0;
        if (a.ahead(up, to_a)) { need = to_a - a.h; who = 1; }
        if (b && b->ahead(!up, to_b)) { R n = b->h - to_b; if (!who || (up ? n < need : need < n)) { need = n; who = 2; } }
        bool reach = who && (up ? need <= flows : flows <= need) && (zero(ease) || need * pace / rate < R(1));
        if (!reach) { a.h = a.h + flows; if (b) b->h = b->h - flows; return; }
        R log;
        if (!zero(ease)) { R part = -(need * pace / rate); mpfr_log1p(log.v, part.v, MPFR_RNDN); }
        time = time - (zero(ease) ? need / rate : -log / pace);
        if (who == 1) { a.change(up, to_a); if (b) b->give(-need); } else { b->change(!up, to_b); a.give(need); }
    }
}

// How many days of full light there have been by a time in days since the beginning of a year, at a latitude: whole years, whole
// days, and the last day's part. A day's light is an f64, as in vanaspati, here by tangents: cos w = -tan(latitude) tan(declination).
static Q light_until(const Q &at, const R &latitude) {
    static std::map<std::pair<std::string, int>, Q> known;
    R most(dec("8999", "100")), where = latitude < -most ? -most : most < latitude ? most : latitude, turn = Pi() / R(180);
    std::string who(mpfr_get_str(nullptr, new mpfr_exp_t, 16, 0, where.v, MPFR_RNDN));
    auto light = [&](int day) {
        auto there = known.find({who, day});
        if (there != known.end()) return there->second;
        R declination = R(dec("2344", "100")) * Sin(R(2) * Pi() * R(Q(284 + day, 365)));
        R noon = -(Tan(where * turn) * Tan(declination * turn)), sets;
        if (R(1) < noon) noon = R(1);
        if (noon < R(-1)) noon = R(-1);
        mpfr_acos(sets.v, noon.v, MPFR_RNDN);
        R part = R(3) * sets / Pi() - R(1);
        if (part < R(0)) part = R(0);
        if (R(1) < part) part = R(1);
        Q q; mpq_set_d(q.get_mpq_t(), mpfr_get_d(part.v, MPFR_RNDN));
        return known[{who, day}] = q;
    };
    mpz_class days = at.get_num() / at.get_den(), years = days / 365;
    int day = mpz_class(days % 365).get_si();
    Q sum = (at - days) * light(day + 1);
    for (int k = 0; k < day; k++) sum += light(k + 1);
    if (years > 0) for (int k = 0; k < 365; k++) sum += years * light(k + 1);
    return sum;
}

// The place on an ellipse, by the angle from its focus and the distance there, r = a (1 - e²) / (1 + e cos v): not by the axes. Kepler's
// equation is solved from half a turn on, from where Newton's rule never leaves the right side, and with half angles.
struct Ellipse { R angle, distance; };
static R full(const R &x) { R r, turn = R(2) * Pi(); mpfr_fmod(r.v, x.v, turn.v, MPFR_RNDN); return r < R(0) ? r + turn : r; }
static Ellipse ellipse(const Q &radius, const Q &e, const R &mean) {
    R m = full(mean), E = Pi();
    bool back = Pi() < m;
    if (back) m = R(2) * Pi() - m;
    for (int k = 0; k < 400; k++) {
        R by = (E - R(e) * Sin(E) - m) / (R(1) - R(e) * Cos(E));
        E = E - by;
        if (zero(by) || mpfr_get_exp(by.v) < -R::bits + 200) break;
    }
    R half = E / R(2), up = Sqrt(R(Q(1 + e))) * Sin(half), along = Sqrt(R(Q(1 - e))) * Cos(half), v;
    mpfr_atan2(v.v, up.v, along.v, MPFR_RNDN);
    v = R(2) * v;
    R r = R(Q(radius * (1 - e * e))) / (R(1) + R(e) * Cos(v));
    return {back && !zero(v) ? R(2) * Pi() - v : v, r};
}
// The mean anomaly of a true one, in radians, by the half angle.
static R mean_of(const R &v, const Q &e) {
    R half = full(v) / R(2), up = Sqrt(R(Q(1 - e))) * Sin(half), along = Sqrt(R(Q(1 + e))) * Cos(half), E;
    mpfr_atan2(E.v, up.v, along.v, MPFR_RNDN);
    E = R(2) * E;
    return E - R(e) * Sin(E);
}
// How far north the sun is, in degrees.
static R sun_north(const Q &days) { return -(R(Q(2344, 100)) * Cos(R(Q(2 * (days + Q(21, 2)) / 365)) * Pi())); }
static R degrees(const Q &d) { return R(d) * Pi() / R(180); }
// What is next to nothing beside the 1 that it comes from is what MPFR has left of a 0.
static R clean(const R &x) { return !zero(x) && mpfr_get_exp(x.v) < -R::bits + 400 ? R(0) : x; }
static Q part(const Q &x) { return x < 0 ? Q(0) : x > 1 ? Q(1) : x; }
static R cloudy(const Q &n) { return n == 0 ? R(1) : R(1) - R(3) * Pow(R(n), R(Q(17, 5))) / R(4); }

static const std::map<std::string, std::function<void(const Args &, Out &)>> WORK = {
    {"sum.f32", [](const Args &a, Out &out) { nearest(all(a, 0), out); }},
    {"sum.products", [](const Args &a, Out &out) { R s; for (size_t k = a.size(); k > 0; k -= 2) s = s + a[k - 1].r * a[k - 2].r; nearest(s, out); }},
    {"sum.f64", [](const Args &a, Out &out) { nearest(all(a, 0), out); }},
    {"sum.f64_times", [](const Args &a, Out &out) { R s; for (size_t k = 1; k < a.size(); k++) s = s + a[k].r * a[0].r; nearest(s, out); }},
    {"sum.reaches", [](const Args &a, Out &out) { R s = all(a, 2); out.i(a[0].r <= s); out.i(a[1].r <= s); }},
    {"wide.sum", [](const Args &a, Out &out) { out(all(a, 0)); }},
    {"wide.difference", [](const Args &a, Out &out) { R s = -all(a, 3); for (size_t k = 0; k < 3; k++) s = s + a[k].r; out(s); }},
    {"wide.product", [](const Args &a, Out &out) { R s; for (int i = 0; i < 3; i++) for (int k = 3; k < 6; k++) s = s + a[size_t(i)].r * a[size_t(k)].r; out(s); }},
    {"wide.quotient", [](const Args &a, Out &out) { out((a[0].r + a[1].r + a[2].r) / (a[3].r + a[4].r + a[5].r)); }},
    {"wide.root", [](const Args &a, Out &out) { R r; mpfr_rec_sqrt(r.v, all(a, 0).v, MPFR_RNDN); out(zero(all(a, 0)) ? R(0) : R(1) / r); }},
    {"wide.exact", [](const Args &a, Out &out) { out(Q(a[1].q + a[0].q)); out(Q(a[1].q * a[0].q)); }},
    {"wide.rounded", [](const Args &a, Out &out) { nearest(all(a, 0), out); }},
    {"wide.sincos", [](const Args &a, Out &out) {
        // From the tangent of the half: 2t/(1 + t²) and (1 - t²)/(1 + t²).
        R t = Tan(a[0].r / R(2)), k = R(1) + t * t;
        out(R(2) * t / k);
        out((R(1) - t) * (R(1) + t) / k);
    }},
    {"wide.decay", [](const Args &a, Out &out) { out(R(1) / Exp(a[0].r)); out(-Expm1(-a[0].r)); }},
    {"exact.sum", [](const Args &a, Out &out) {
        // What is added and what is taken away, each by itself.
        Q s[2];
        for (size_t k = a.size(); k > 0; k -= 4) s[a[k - 4].q != 0] += a[k - 1].q * a[k - 2].q * a[k - 3].q;
        out.i(cmp(s[0], s[1]) > 0 ? 1 : cmp(s[0], s[1]) < 0 ? -1 : 0);
        out(Q(s[0] - s[1]));
    }},
    {"exact.root_sum", [](const Args &a, Out &out) {
        R far;
        mpfr_hypot(far.v, a[3].r.v, a[4].r.v, MPFR_RNDN);
        out(a[2].r * far + a[1].r * a[0].r);
    }},
    {"camera.default", [](const Args &, Out &out) { R r; mpfr_const_pi(r.v, MPFR_RNDN); out(R(60) * r / R(180)); out(Q(16, 9)); }},
    {"camera.view_matrix", [](const Args &a, Out &out) { print(view(three(a, 0), three(a, 3), three(a, 6)), out); }},
    {"camera.projection_matrix", [](const Args &a, Out &out) { print(perspective(a[0].r, a[1].r, a[2].r, a[3].r), out); }},
    {"camera.view_projection", [](const Args &a, Out &out) { print(perspective(a[9].r, a[10].r, a[11].r, a[12].r) * view(three(a, 0), three(a, 3), three(a, 6)), out); }},
    {"sight.point", [](const Args &a, Out &out) {
        // By the matrix, as a place on the unit square.
        V s = shown(a, 15);
        bool first = gone(s[2], s[3]), last = gone(s[3] - s[2], s[3]);
        if (!(R(0) < s[3]) || (!first && s[2] < R(0)) || (!last && s[3] < s[2])) { out.i(0); for (int i = 0; i < 3; i++) out.i(0); return; }
        out.i(1);
        out((R(1) + s[0] / s[3]) * a[13].r / R(2));
        out((R(1) - s[1] / s[3]) * a[14].r / R(2));
        if (first) out.i(0); else if (last) out.i(1); else out(s[2] / s[3]);
    }},
    {"sight.line", [](const Args &a, Out &out) {
        // Cut off where the matrix' depth is 0.
        V p = shown(a, 15), q = shown(a, 18);
        auto before = [](const V &s) { return s[2] < R(0) && !gone(s[2], s[3]); };
        if (before(p) && before(q)) { for (int i = 0; i < 5; i++) out.i(0); return; }
        V cut = along(minus(along(p, q[2]), along(q, p[2])), R(1) / (q[2] - p[2]));
        if (before(p)) p = cut; else if (before(q)) q = cut;
        out.i(1);
        for (const V &s : {p, q}) { out((R(1) + s[0] / s[3]) * a[13].r / R(2)); out((R(1) - s[1] / s[3]) * a[14].r / R(2)); }
    }},
    {"sight.ray", [](const Args &a, Out &out) {
        V d = through(a);
        for (auto &x : d) out(gone(x, R(1)) ? R(0) : x);
    }},
    {"sight.hit", [](const Args &a, Out &out) {
        // How near the ray comes to the middle of the ball, and half of what the ball cuts out of it.
        Q c = -a[20].q * a[20].q;
        for (int i = 0; i < 3; i++) c += (a[17 + i].q - a[i].q) * (a[17 + i].q - a[i].q);
        V d = through(a), q = minus(three(a, 17), three(a, 0));
        V past = {q[1] * d[2] - q[2] * d[1], q[2] * d[0] - q[0] * d[2], q[0] * d[1] - q[1] * d[0]};
        R r2 = a[20].r * a[20].r, half = r2 - dot(past, past), on = dot(q, d);
        bool touches = gone(half, dot(q, q));
        if (c <= 0 || !(R(0) < on) || (!touches && half < R(0))) { out.i(0); out.i(0); return; }
        out.i(1);
        out(touches ? on : on - Sqrt(half));
    }},
    {"sight.sees", [](const Args &a, Out &out) {
        // Each plane of the view by its direction outwards, 1 long.
        M m = view(three(a, 0), three(a, 3), three(a, 6));
        V q(3);
        for (int r = 0; r < 3; r++) q[r] = m[r][0] * (a[15].r - a[0].r) + m[r][1] * (a[16].r - a[1].r) + m[r][2] * (a[17].r - a[2].r);
        R up = a[9].r / R(2), side, t = Tan(up) * a[10].r, radius = a[18].r, ahead = -q[2];
        mpfr_atan(side.v, t.v, MPFR_RNDN);
        R out_by[6] = {a[11].r - ahead, ahead - a[12].r, q[0] * Cos(side) - ahead * Sin(side), -(q[0] * Cos(side)) - ahead * Sin(side), q[1] * Cos(up) - ahead * Sin(up), -(q[1] * Cos(up)) - ahead * Sin(up)};
        bool seen = true;
        R size = Sqrt(dot(q, q)) + radius + R(1);
        for (auto &x : out_by) if (radius < x && !gone(x - radius, size)) seen = false;
        out.i(seen);
    }},
    {"ortho.projection_matrix", [](const Args &a, Out &out) {
        // Each axis goes from -1 at one end to 1 at the other; depth from 0 at near to 1 at far, looking along -z.
        Q s[3], t[3];
        for (int k = 0; k < 2; k++) {
            Q l = a[2 * k].q, h = a[2 * k + 1].q;
            s[k] = Q(2) / (h - l);
            t[k] = Q(1) - s[k] * h;
        }
        s[2] = Q(-1) / (a[5].q - a[4].q);
        t[2] = -a[4].q / (a[5].q - a[4].q);
        for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) out(c == 3 ? (r == 3 ? Q(1) : t[r]) : r == c ? s[c] : Q(0));
    }},
    {"aabb.from_center", [](const Args &a, Out &out) {
        for (int i = 0; i < 3; i++) out(least(a[i].q - a[i + 3].q, a[i].q + a[i + 3].q));
        for (int i = 0; i < 3; i++) out(most(a[i].q - a[i + 3].q, a[i].q + a[i + 3].q));
    }},
    {"aabb.center", [](const Args &a, Out &out) { for (int i = 0; i < 3; i++) out(Q(a[i].q + (a[i + 3].q - a[i].q) / 2)); }},
    {"aabb.is_visible", [](const Args &a, Out &out) {
        M m(4, V(4));
        for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) m[r][c] = a[4 * c + r].r;
        out.i(seen(m, three(a, 16), three(a, 19)));
    }},
    {"aabb.is_visible_from", [](const Args &a, Out &out) {
        out.i(seen(perspective(a[9].r, a[10].r, a[11].r, a[12].r) * view(three(a, 0), three(a, 3), three(a, 6)), three(a, 13), three(a, 16)));
    }},
    {"orbit.rotate", [](const Args &a, Out &out) {
        Q yaw = a[0].q, pitch = a[1].q;
        for (size_t k = 4; k < a.size(); k += 2) {
            yaw += a[k].q;
            pitch += a[k + 1].q;
            if (pitch < a[2].q) pitch = a[2].q;
            if (pitch > a[3].q) pitch = a[3].q;
        }
        out(yaw);
        out(pitch);
    }},
    {"orbit.zoom", [](const Args &a, Out &out) {
        Q d = a[0].q;
        for (size_t k = 3; k < a.size(); k++) { d -= a[k].q; if (d < a[1].q) d = a[1].q; if (d > a[2].q) d = a[2].q; }
        out(d);
    }},
    {"orbit.apply", [](const Args &a, Out &out) {
        // Products of sines and cosines as sums of angles.
        R d = a[0].r, y = a[1].r, p = a[2].r;
        out(a[3].r + d * (Sin(y + p) + Sin(y - p)) / R(2));
        out(a[4].r + d * Sin(p));
        out(a[5].r + d * (Cos(y + p) + Cos(y - p)) / R(2));
    }},
    {"fly.rotate", [](const Args &a, Out &out) {
        // The pitch in terms of how much room is left above it.
        Q yaw = 0, room = Q(3, 2) - a[1].q;
        for (size_t k = 2; k < a.size(); k += 2) {
            yaw += a[k].q;
            room -= a[k + 1].q;
            room = room < 0 ? Q(0) : room > 3 ? Q(3) : room;
        }
        out(Q(yaw + a[0].q));
        out(Q(Q(3, 2) - room));
    }},
    {"fly.directions", [](const Args &a, Out &out) {
        R y = a[0].r, p = a[1].r;
        out((Sin(y + p) + Sin(y - p)) / R(2));
        out(Sin(p));
        out((Cos(y + p) + Cos(y - p)) / R(2));
        out(-Cos(y));
        out(R(0));
        out(Sin(y));
    }},
    {"fly.fly", [](const Args &a, Out &out) {
        R y = a[1].r, p = a[2].r;
        V f = {(Sin(y + p) + Sin(y - p)) / R(2), Sin(p), (Cos(y + p) + Cos(y - p)) / R(2)}, at = three(a, 3), step;
        V r = {-Cos(y), R(0), Sin(y)}, u = {R(0), R(1), R(0)};
        for (int i = 0; i < 3; i++) step.push_back(a[0].r * a[9].r * (f[i] * a[6].r + r[i] * a[7].r + u[i] * a[8].r));
        for (long n = 0; n < a[10].i; n++) for (int i = 0; i < 3; i++) at[i] = at[i] + step[i];
        for (auto &x : at) out(x);
        for (int i = 0; i < 3; i++) out(at[i] + f[i]);
    }},
    {"fly.flights", [](const Args &a, Out &out) {
        // Each way by sums of angles, and the last one first.
        V at(3), f(3);
        for (size_t k = a.size(); k > 4; k -= 6) {
            const Arg *t = &a[k - 6];
            R y = t[0].r, p = t[1].r, way = a[0].r * t[5].r;
            V g = {(Sin(y + p) + Sin(y - p)) / R(2), Sin(p), (Cos(y + p) + Cos(y - p)) / R(2)}, r = {-Cos(y), R(0), Sin(y)};
            for (size_t i = 0; i < 3; i++) at[i] = at[i] + way * (g[i] * t[2].r + r[i] * t[3].r + (i == 1 ? t[4].r : R(0)));
            if (k == a.size()) f = g;
        }
        for (size_t i = 0; i < 3; i++) at[i] = at[i] + a[1 + i].r;
        for (auto &x : at) out(x);
        for (size_t i = 0; i < 3; i++) out(at[i] + f[i]);
    }},
    {"follow.path", [](const Args &a, Out &out) {
        // How much each place where the camera wanted to be counts in the end: what of it is left after the frames behind it.
        V at(3);
        R left(1);
        for (size_t k = a.size(); k > 7; k -= 4) {
            R stays = Exp(-R(most(a[0].q * a[k - 1].q, Q(0))));
            for (size_t i = 0; i < 3; i++) at[i] = at[i] + left * (R(1) - stays) * (a[k - 4 + i].r + a[1 + i].r);
            left = left * stays;
        }
        for (size_t i = 0; i < 3; i++) out(at[i] + left * a[4 + i].r);
    }},
    {"follow.follow", [](const Args &a, Out &out) {
        // After n frames e^(-n·s·dt) of the way is left.
        Q way = most(a[0].q * a[10].q, Q(0)) * Q(a[11].i);
        R gone = -Expm1(-R(way));
        for (int i = 0; i < 3; i++) { R end = a[7 + i].r + a[1 + i].r; out(a[4 + i].r + (end - a[4 + i].r) * gone); }
    }},
    {"transform.matrix", [](const Args &a, Out &out) { print(placed(a, 0), out); }},
    {"transform.propagate", [](const Args &a, Out &out) {
        M m = placed(a, a.size() - 10);              // from the leaf up to the root
        for (size_t k = a.size() - 10; k > 0; k -= 10) m = placed(a, k - 10) * m;
        print(m, out);
    }},
    {"model.place", [](const Args &a, Out &out) {
        // By rows of the first and columns of the second.
        for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) { R s; for (int k = 3; k >= 0; k--) s = s + a[16 + 4 * c + k].r * a[4 * k + r].r; out(s); }
    }},
    {"figure.between", [](const Args &a, Out &out) { out((R(1) - a[2].r) * a[0].r + a[2].r * a[1].r); }},
    {"nav.step", [](const Args &a, Out &out) {
        // The velocity as the way of one second: a share of the vector to the waypoint.
        R dx = a[2].r - a[0].r, dy = a[3].r - a[1].r, far;
        mpfr_hypot(far.v, dx.v, dy.v, MPFR_RNDN);
        R reach = a[4].r; mpfr_abs(reach.v, reach.v, MPFR_RNDN);
        if (far <= reach || far < R(Q(1, 1 << 23))) { out.i(1); out(R(0)); out(R(0)); return; }
        R share = a[5].r / (a[6].i && far < R(4) * reach ? R(4) * a[4].r : far);
        out.i(0); out(share * dx); out(share * dy);
    }},
    {"npc.stimulate", [](const Args &a, Out &out) {
        // Counted from -1 up.
        Q up = a[0].q + 1;
        for (size_t k = 1; k < a.size(); k++) { up += a[k].q > 1 ? Q(1) : a[k].q < -1 ? Q(-1) : a[k].q; up = up < 0 ? Q(0) : up > 2 ? Q(2) : up; }
        out(Q(up - 1));
    }},
    {"npc.decay", [](const Args &a, Out &out) {
        R left = R(1) - (a[1].q < 0 ? R(0) : a[1].q > 1 ? R(1) : a[1].r), m = a[0].r;
        for (long n = 0; n < a[2].i; n++) m = m * left;
        out(m);
    }},
    {"npc.intensity", [](const Args &a, Out &out) { R s; for (auto &x : a) mpfr_hypot(s.v, s.v, x.r.v, MPFR_RNDN); out(s); }},
    {"nav.reached", [](const Args &a, Out &out) {
        R far; mpfr_hypot(far.v, (a[2].r - a[0].r).v, (a[3].r - a[1].r).v, MPFR_RNDN);
        R r = a[4].r; mpfr_abs(r.v, r.v, MPFR_RNDN);
        out.i(far <= r || far < R(Q(1, 1 << 23)));
    }},
    {"scene.number_f32", [](const Args &a, Out &out) { out(decimal(a[0].s)); }},
    {"scene.number_f64", [](const Args &a, Out &out) { out(decimal(a[0].s)); }},
    {"scene.saved", [](const Args &a, Out &out) { out(a[0].q); }},
    {"turn.set", around}, {"turn.saved", around},
    {"input.mouse_delta", [](const Args &a, Out &out) {
        Q sum = 0;
        for (size_t k = 1; k < a.size(); k++) sum += a[k].q - a[k - 1].q;
        out(sum);
    }},
    {"input.scroll_delta", [](const Args &a, Out &out) { R s; for (size_t k = a.size(); k-- > 0;) s = s + a[k].r; out(s); }},
    // The first order by the numbers in which every rule holds that is not on a circle. Whether a rule is on one is
    // seen by walking from its end back to its beginning; with up to six systems all orders are tried.
    {"world.order", [](const Args &a, Out &out) {
        int n = a[0].i;
        auto stage = [&](int v) { return a[1 + 2 * v].i; };
        auto name = [&](int v) { return a[2 + 2 * v].i; };
        std::vector<std::vector<bool>> first(n, std::vector<bool>(n));   // first[u][v]: u runs before v
        for (size_t k = 1 + 2 * n; k < a.size(); k += 3)
            for (int o = 0; o < n; o++)
                if (name(o) == a[k + 2].i && stage(o) == stage(a[k].i)) {
                    if (a[k + 1].i) first[a[k].i][o] = true; else first[o][a[k].i] = true;
                }
        auto leads = [&](int from, int to) {
            std::vector<int> walk{from};
            std::vector<bool> been(n);
            been[from] = true;
            for (size_t i = 0; i < walk.size(); i++) {
                if (walk[i] == to) return true;
                for (int v = 0; v < n; v++) if (first[walk[i]][v] && !been[v]) { been[v] = true; walk.push_back(v); }
            }
            return false;
        };
        std::vector<std::vector<bool>> holds(n, std::vector<bool>(n));
        for (int u = 0; u < n; u++) for (int v = 0; v < n; v++) holds[u][v] = stage(u) < stage(v) || (first[u][v] && !leads(v, u));
        std::vector<int> order(n);
        std::iota(order.begin(), order.end(), 0);
        if (n <= 6) {
            auto good = [&] { for (int i = 0; i < n; i++) for (int j = i; j < n; j++) if (holds[order[j]][order[i]]) return false; return true; };
            while (!good()) if (!std::next_permutation(order.begin(), order.end())) { order.clear(); break; }
        } else {
            std::vector<bool> placed(n);
            for (int i = 0; i < n; i++)
                for (int v = 0; v < n; v++) {
                    bool free = !placed[v];
                    for (int u = 0; u < n; u++) if (holds[u][v] && !placed[u]) free = false;
                    if (free) { order[i] = v; placed[v] = true; break; }
                }
        }
        for (int v : order) out.i(v);
    }},
    {"clock.steps", [](const Args &a, Out &out) {
        // After each tick all but what is less than a step is used up, so the steps are the whole part of the sum.
        Q sum = 0, before = 0, longest = 0;
        for (size_t k = 1; k < a.size(); k++) {
            sum += most(a[k].q, Q(0));
            Q now = floor(sum / a[0].q);
            longest = most(longest, now - before);
            before = now;
        }
        out(sum); out(before); out(longest);
    }},
    // The largest number of steps that take no longer than the ticks did, bit by bit from the top.
    {"clock.pending", [](const Args &a, Out &out) {
        Q sum = 0, n = 0;
        for (size_t k = 1; k < a.size(); k++) sum += most(a[k].q, Q(0));
        for (Q bit = Q(1L << 31); bit >= 1; bit /= 2) if ((n + bit) * a[0].q <= sum) n += bit;
        out(n);
    }},
    {"clock.pending_at_rate", [](const Args &a, Out &out) {
        Q sum = 0, n = 0;
        for (size_t k = 2; k < a.size(); k++) sum += most(a[k].q, Q(0));
        for (Q bit = Q(1L << 31); bit >= 1; bit /= 2) if ((n + bit) * Q(a[1].i) / Q(a[0].i) <= sum) n += bit;
        out(n);
    }},
    {"clock.steps_at_rate", [](const Args &a, Out &out) {
        Q sum = 0;
        for (size_t k = 2; k < a.size(); k++) sum += most(a[k].q, Q(0));
        out(floor(sum * Q(a[0].i) / Q(a[1].i)));
    }},
    // All the time there was, in steps, without the whole ones.
    {"clock.part", [](const Args &a, Out &out) {
        Q sum = 0;
        for (size_t k = 1; k < a.size(); k++) sum += most(a[k].q, Q(0));
        out(Q(sum / a[0].q - floor(sum / a[0].q)));
    }},
    {"clock.part_at_rate", [](const Args &a, Out &out) {
        Q sum = 0;
        for (size_t k = 2; k < a.size(); k++) sum += most(a[k].q, Q(0));
        sum = sum * Q(a[0].i) / Q(a[1].i);
        out(Q(sum - floor(sum)));
    }},
    {"anim.tick", [](const Args &a, Out &out) {
        // The blend ends with the first tick at which the sum reaches its length. The new clip has been running since the first.
        Q sum = 0;
        long ended = 0;
        for (size_t k = 3; k < a.size(); k++) { sum += most(a[k].q, Q(0)); if (!ended && sum >= a[0].q) ended = long(k) - 2; }
        out.i(ended);
        out(Q(sum * a[ended ? 2 : 1].q));
        out(ended ? Q(0) : Q(sum * a[2].q));
        out(ended ? Q(0) : Q(sum / a[0].q));
    }},
    {"anim.around", [](const Args &a, Out &out) {
        // Whole rounds are taken off by halves: first as many as the largest power of two that fits, then the next one.
        Q length = a[0].q, x = a[1].q;
        for (size_t k = 2; k < a.size(); k += 2) x += most(a[k].q, Q(0)) * a[k + 1].q;
        Q many = length;
        while (many <= x || many <= -x) many *= 2;
        if (x < 0) x += many;
        for (; many >= length; many /= 2) if (x >= many) x -= many;
        out(x);
    }},
    {"anim.once", [](const Args &a, Out &out) {
        // A tick takes x to x + by, held between 0 and the length. Two of those are one of the same kind, x + by held between
        // two other limits, so all ticks are put together first, and the beginning goes into the result.
        Q length = a[0].q, by = 0, low = 0, high = length;
        auto held = [&](Q x, Q least, Q greatest) { return x < least ? least : x > greatest ? greatest : x; };
        for (size_t k = 2; k < a.size(); k += 2) {
            Q more = most(a[k].q, Q(0)) * a[k + 1].q;
            by += more;
            low = held(low + more, Q(0), length);
            high = held(high + more, Q(0), length);
        }
        Q x = held(a[1].q + by, low, high);
        out.i(a[a.size() - 1].q < 0 ? x == 0 : x == length);
        out(x);
    }},
    {"sound.step_fade", [](const Args &a, Out &out) {
        // Counted from the end it moves to: what is missing shrinks by each step until nothing is.
        bool down = a[2].i;
        Q missing = down ? a[0].q : Q(1 - a[0].q);
        long stopped = 0;
        for (size_t k = 3; k < a.size(); k += 2) {
            Q step = a[k + 1].q > 0 ? Q(most(a[k].q, Q(0)) / a[k + 1].q) : Q(1);
            missing = most(missing - step, Q(0));
            if (down && missing == 0 && !stopped) stopped = long(k - 3) / 2 + 1;
        }
        Q fade = down ? missing : Q(1 - missing);
        out(Q(a[1].q * fade)); out(fade); out.i(stopped);
    }},
    {"sound.spatial_gain", [](const Args &a, Out &out) {
        Q d = a[0].q, m = a[1].q;
        if (!(d < m)) { out(Q(0)); return; }
        if (m == 0) { out(Q(1)); return; }
        Q g = (m - d) / m;
        out(g < 0 ? Q(0) : g > 1 ? Q(1) : g);
    }},
    {"sound.spatial_pan", [](const Args &a, Out &out) {
        Q x = a[0].q, m = a[1].q;
        out(m <= 0 ? Q(0) : x >= m ? Q(1) : x <= -m ? Q(-1) : Q(x / m));
    }},
    {"sound.sides", [](const Args &a, Out &out) {
        // By angles: how far round it is from straight ahead, halved, and the sine and cosine of that and 45 degrees.
        V way = minus(three(a, 6), three(a, 0)), right = three(a, 3);
        R far = Sqrt(dot(way, way)), length = Sqrt(dot(right, right)), side = dot(way, right), m = a[9].r;
        if (m <= R(0) || m <= far) { out(Q(0)); out(Q(0)); return; }
        R ahead = 0;
        if (!zero(length)) {
            R from = far < R(1) ? length : R(far * length), up = R(from * from) - side * side;
            mpfr_atan2(ahead.v, side.v, Sqrt(up < R(0) ? R(0) : up).v, MPFR_RNDN);
        }
        R turn = (Pi() / R(2) + ahead) / R(2), gain = (m - far) / m;
        // Straight to one side nothing is left but the last of the digits.
        auto none = [](const R &x) { return !zero(x) && mpfr_get_exp(x.v) < -4000 ? R(0) : x; };
        out(none(gain * Cos(turn))); out(none(gain * Sin(turn)));
    }},
    {"sound.effective", [](const Args &a, Out &out) { out(Q(a[1].q * a[0].q)); }},
    {"acoustics.speed_of_sound", [](const Args &a, Out &out) { out(Q((dec("331300", "1") + Q(606) * a[0].q) / 1000)); }},
    {"acoustics.doppler", [](const Args &a, Out &out) {
        Q c = (Q(331300) + Q(606) * a[3].q) / 1000;
        out(Q(a[0].q * (Q(1) + (a[2].q - a[1].q) / (c + a[1].q))));
    }},
    {"acoustics.distance_attenuation", [](const Args &a, Out &out) {
        if (!(a[1].q > 0)) { out(Q(0)); return; }
        R r = a[1].r; mpfr_sqr(r.v, r.v, MPFR_RNDN);
        out(a[0].r / (r * Pi()) / R(4));
    }},
    {"acoustics.rt60", [](const Args &a, Out &out) { out(Q(a[0].q * dec("161", "1000") / a[1].q)); }},
    {"acoustics.room", [](const Args &a, Out &out) {
        // Each triangle's shadow on the ground times its mean height, and Heron's area from the lengths of its sides.
        Q volume = 0;
        R area;
        for (size_t k = 1; k < a.size(); k += 9) {
            auto at = [&](int corner, int axis) -> const Q & { return a[k + size_t(3 * (corner % 3) + axis)].q; };
            Q shadow = 0, height = 0, side[3];
            for (int i = 0; i < 3; i++) {
                shadow += at(i, 0) * at(i + 1, 1) - at(i + 1, 0) * at(i, 1);
                height += at(i, 2);
                for (int j = 0; j < 3; j++) side[i] += (at(i + 1, j) - at(i, j)) * (at(i + 1, j) - at(i, j));
            }
            volume += shadow / 2 * height / 3;
            Q left = side[0] + side[1] - side[2];
            area = area + Sqrt(R(Q(4 * side[0] * side[1] - left * left))) / R(4);
        }
        if (volume < 0) volume = -volume;
        out(volume);
        out(R(Q(volume * 161)) / (R(1000) * area * a[0].r));
    }},
    {"sound.position", [](const Args &a, Out &out) { out(Q(Q(a[0].i) * Q(1024) / Q(a[1].i))); }},
    {"acoustics.directivity", [](const Args &a, Out &out) {
        // The angle from the three sides of the triangle that the two directions make.
        V u = three(a, 1), v = three(a, 4), w = minus(u, v);
        R c = (dot(u, u) + dot(v, v) - dot(w, w)) / (R(2) * Sqrt(dot(u, u) * dot(v, v)));
        static const long base[] = {100, 50, 75, 37, 0}, share[] = {0, 50, 25, 63, 100};
        R g = (R(base[a[0].i]) + R(share[a[0].i]) * c) / R(100);
        if (a[0].i == 4) mpfr_abs(g.v, g.v, MPFR_RNDN);
        out(g < R(0) ? R(0) : g);
    }},
    {"acoustics.wall", [](const Args &a, Out &out) {
        // As the part of the energy that comes through, with the decibels last.
        R x = Pi() * a[0].r * a[1].r / R(415), stopped = x * x * Exp10(R(Q(-3, 10)));
        if (a[0].q >= a[2].q * 2) stopped = stopped * (a[3].q < Q(1, 1000) ? R(Q(1, 1000)) : a[3].r) * Sqrt(R(10));
        else if (a[0].q * 2 >= a[2].q) stopped = stopped * (a[3].r + a[1].r / (R(485) * Sqrt(a[0].r)));
        if (stopped < R(1)) stopped = R(1);
        R lg; mpfr_log10(lg.v, stopped.v, MPFR_RNDN);
        out(R(10) * lg);
        out(R(1) / stopped);
    }},
    {"acoustics.portal", [](const Args &a, Out &out) {
        V in = minus(three(a, 3), three(a, 0)), on = minus(three(a, 11), three(a, 3)), n = three(a, 6);
        R area = a[9].r * a[10].r, r = dot(in, in), s = dot(on, on);
        bool shut = area <= R(0) || zero(r) || zero(s);
        // Both cosines and both squares of the distances in one: |in·n|·|on·n| / (|n|²·r^1.5·s^1.5).
        R part;
        if (!shut) {
            part = dot(in, n) * dot(on, n) / dot(n, n) / Sqrt(r) / Sqrt(s);
            mpfr_abs(part.v, part.v, MPFR_RNDN);
            R spread = area / (R(4) * Pi() * r * s);
            if (spread < R(1)) part = part * spread;
        }
        R c = R(Q((Q(331300) + Q(606) * a[14].q) / 1000));
        for (long hz : {63, 125, 250, 500, 1000, 2000, 4000, 8000}) out(shut ? R(0) : part / (R(1) + c / (R(hz) * Sqrt(area))));
    }},
    {"acoustics.delays", [](const Args &a, Out &out) {
        Q x = a[0].q, y = a[1].q, z = a[2].q, samples = Q(a[3].i * 2) * Q(100, 34342);  // 343.42 m/s
        Q longest = most(x, most(y, z));
        for (Q d : {x, y, z, Q((x + y) / 2), Q((x + z) / 2), Q((y + z) / 2), Q((x + y + z) / 3), longest}) out(most(floor(d * samples), Q(1)));
    }},
    {"acoustics.absorption", [](const Args &a, Out &out) {
        // ISO 9613-1:1993, with every relaxation as 2·(f²/fr)/(1 + (f/fr)²) over 2·f², as its annex has it.
        R t = a[2].r + R("273.15"), t0("293.15"), f = a[0].r;
        R psat = Exp10(R("4.6151") - R("6.8346") * Pow(R("273.16") / t, R("1.261")));
        R h = a[1].r * psat, ratio = t / t0;
        R o = R(24) + R("4.04e4") * h * (R("0.02") + h) / (R("0.391") + h);
        R cube; mpfr_rootn_ui(cube.v, ratio.v, 3, MPFR_RNDN);
        R n = (R(9) + R(280) * h * Exp(R("4.170") * (R(1) - R(1) / cube))) / Sqrt(ratio);
        auto relax = [&](const R &fr) { R q = f / fr; return R(1) / fr / (R(1) + q * q); };
        R both = R("0.01275") / Exp(R("2239.1") / t) * relax(o) + R("0.1068") / Exp(R("3352.0") / t) * relax(n);
        R five = ratio * ratio * Sqrt(ratio);
        out(R("8.686") * f * f * (R("1.84e-11") * Sqrt(ratio) + both / five));
    }},
    {"net.interpolate", [](const Args &a, Out &out) {
        Q sum = 0;
        for (size_t k = 6; k < a.size(); k++) sum += most(a[k].q, Q(0));
        Q s = least(sum, Q(1));
        out(s);
        out.i(sum >= 1);
        for (int i = 0; i < 3; i++) out(Q((1 - s) * a[i].q + s * a[i + 3].q));
    }},
    {"turn.further", [](const Args &a, Out &out) {
        // As matrices: the second turn's rows of Hamilton's rule times the first turn, and the length is that of both.
        Q p = a[4].q, q = a[5].q, r = a[6].q, s = a[7].q;
        Q rows[4][4] = {{s, -r, q, p}, {r, s, -p, q}, {-q, p, s, r}, {-p, -q, -r, s}};
        Q first = 0, second = 0;
        for (int i = 0; i < 4; i++) { first += a[i].q * a[i].q; second += a[4 + i].q * a[4 + i].q; }
        for (auto &row : rows) {
            Q sum = 0;
            for (int i = 0; i < 4; i++) sum += row[i] * a[i].q;
            if (first == 0 || second == 0) out(a[&row - rows].q); else out(R(sum) / Sqrt(R(Q(first * second))));
        }
    }},
    {"net.turn", [](const Args &a, Out &out) {
        // By the angle's two sides: from the first turn towards the second, or towards its opposite if that is nearer.
        Q sum = 0, with = 0;
        for (size_t k = 8; k < a.size(); k++) sum += most(a[k].q, Q(0));
        bool same = sum >= 1;
        for (int i = 0; i < 4; i++) with += a[i].q * a[4 + i].q;
        bool still = true;
        for (int i = 0; i < 4; i++) still = still && a[i].q == a[4 + i].q;
        Q p[4], square = 0;
        for (int i = 0; i < 4; i++) {
            Q to = with < 0 ? Q(-a[4 + i].q) : a[4 + i].q;
            p[i] = a[i].q + sum * (to - a[i].q);
            square += p[i] * p[i];
        }
        for (int i = 0; i < 4; i++) {
            if (same || still || square == 0) out(a[4 + i].q); else out(R(p[i]) / Sqrt(R(square)));
        }
    }},
    {"net.contains", [](const Args &a, Out &out) {
        R s;
        for (int i = 0; i < 3; i++) { R d = a[4 + i].r - a[i].r; s = s + d * d; }
        out.i(a[3].q >= 0 && Sqrt(s) <= a[3].r);
    }},
    {"net.check_prediction", [](const Args &a, Out &out) {
        R s;
        for (int i = 0; i < 3; i++) { R d = a[i].r - a[3 + i].r; s = s + d * d; }
        s = Sqrt(s);
        bool wrong = a[6].r < s;
        out.i(wrong);
        out(wrong ? s : R(0));
    }},
    {"net.clock_sync", [](const Args &a, Out &out) {
        // The average as the sum it is: the first sample with 0.9^(n-1), each later one with 0.1·0.9^(what comes after it).
        std::vector<Q> offsets, trips;
        for (size_t k = 1; k < a.size(); k += 3) {
            if (a[k + 2].q < a[k].q) continue;
            offsets.push_back(a[k + 1].q - (a[k].q + a[k + 2].q) / 2);
            trips.push_back(a[k + 2].q - a[k].q);
        }
        Q offset = 0, trip = 0, weight = 1;
        for (size_t k = offsets.size(); k-- > 0;) {
            Q share = k == 0 ? weight : Q(weight / 10);
            offset += share * offsets[k];
            trip += share * trips[k];
            weight *= Q(9, 10);
        }
        out(offset); out(trip); out(Q(a[0].q + offset)); out(Q(a[0].q - offset));
    }},
    {"grading.exposure", [](const Args &a, Out &out) {
        // The pixel is the number of halves n + 1/2 that the brighter value has reached.
        R bright = Exp2(a[0].r) * R(a[1].i);
        long p = 0;
        Q size = a[0].q < 0 ? Q(-a[0].q) : a[0].q;
        if (size * Q(8388608) <= 1) { out.i(a[1].i); return; }
        while (p < 255 && R(Q(2 * p + 1, 2)) <= bright) p++;
        out.i(p);
    }},
    {"histogram.average", [](const Args &a, Out &out) {
        Q s = 0;
        for (size_t k = 0; k < a.size(); k++) s += Q(long(k)) * a[k].q;
        s /= 255;
        mpfr_t near;
        mpfr_init2(near, 53);
        mpfr_set_q(near, s.get_mpq_t(), MPFR_RNDN);
        out(s);
        out.i(mpfr_get_d(near, MPFR_RNDN) < 0.2);
        out.i(mpfr_get_d(near, MPFR_RNDN) > 0.8);
        mpfr_clear(near);
    }},
    {"simd.sum", [](const Args &a, Out &out) { R s; for (size_t k = a.size(); k-- > 0;) s = s + a[k].r; out(s); }},
    {"simd.each", [](const Args &a, Out &out) {
        for (size_t k = 1; k < a.size(); k++) out(a[0].r * a[k].r);
        for (size_t k = 1; k < a.size(); k++) out(a[0].r + a[k].r);
        for (size_t k = 1; k < a.size(); k++) out(a[k].r * R(2));
    }},
    {"simd.dot", [](const Args &a, Out &out) { R s; for (size_t k = a.size(); k > 0; k -= 2) s = s + a[k - 2].r * a[k - 1].r; out(s); }},
    {"profiler.average_fps", [](const Args &a, Out &out) {
        Q mean = 0;
        for (auto &x : a) mean += Q(x.i) / Q(long(a.size()));
        out(Q(Q(1000000000) / mean));
    }},
    {"profiler.default_limit", [](const Args &, Out &out) { out(Q(50, 3)); }},
    {"profiler.system_average", [](const Args &a, Out &out) {
        Q mean = 0, weight = 1;                      // from the last one back, each with nine tenths of what is left
        for (size_t k = a.size(); k-- > 1; weight *= Q(9, 10)) mean += weight / 10 * Q(a[k].i);
        out(Q(mean + weight * Q(a[0].i)));
    }},
    {"profiler.slow_percentage", [](const Args &a, Out &out) { out(Q(100 - 100 * Q(a[1].i - a[0].i) / Q(a[1].i))); }},
    {"profiler.system_text", [](const Args &a, Out &out) {
        long n = a[0].i / 1000, rest = a[0].i % 1000;
        out.i(rest >= 500 ? n + 1 : n);
    }},
    {"profiler.slow_text", [](const Args &a, Out &out) {
        // The one of the two whole numbers beside it that lies nearer.
        Q x = Q(1000 * a[0].i) / Q(a[1].i), low = floor(x), up = x - low, down = low + 1 - x;
        out(up < down ? low : Q(low + 1));
    }},
    {"profiler.slow", [](const Args &a, Out &out) {
        long n = 0;                                  // a whole number is above the limit when it is above its whole part
        for (size_t k = 1; k < a.size(); k++) n += Q(a[k].i) >= floor(a[0].q * 1000000) + 1;
        out.i(n);
    }},
    {"profiler.overlay", [](const Args &a, Out &out) {
        // The largest number of units that is not past the value and half a unit, found bit by bit from the top.
        Q n = long(a.size()), sum = 0, worst = 0;
        for (auto &x : a) { sum += Q(x.i); worst = most(worst, Q(x.i)); }
        auto units = [](const Q &x, const Q &of) {   // x / of
            Q u = 0;
            for (Q bit = Q(1L << 62); bit >= 1; bit /= 2) if ((u + bit - Q(1, 2)) * of <= x) u += bit;
            return u;
        };
        out(sum == 0 ? Q(0) : units(n * 1000000000, sum)); out(units(sum, n * 10000)); out(units(worst, Q(10000)));
        out(Q(sum / n));
    }},
    {"fluid.emit", [](const Args &a, Out &out) {
        // By the end of each tick as many are out as the whole part of rate · time; the limit cuts what a tick gives.
        Q sum = 0, before = 0, last = 0, total = 0;
        for (size_t k = 2; k < a.size(); k++) {
            sum += most(a[0].q * a[k].q, Q(0));
            Q now = floor(sum);
            last = least(now - before, Q(a[1].i));
            total += last;
            before = now;
        }
        out(last); out(total);
    }},
    {"fluid.buoyancy", [](const Args &a, Out &out) {
        Q part = a[5].q < 0 ? Q(0) : a[5].q > 1 ? Q(1) : a[5].q;
        for (int i = 0; i < 3; i++) out(Q(-(a[2 + i].q * part) * a[0].q * a[1].q));
    }},
    {"thermal.apply_heat", [](const Args &a, Out &out) {
        // In heat instead of kelvins: what the body holds above absolute zero.
        Q capacity = a[1].q * a[2].q, held = a[0].q * capacity;
        for (size_t k = 3; k < a.size(); k++) { held += a[k].q; if (held < 0) held = 0; }
        out(Q(held / capacity));
    }},
    {"heat.given", [](const Args &a, Out &out) { Held h(a, 0); for (size_t k = 10; k < a.size(); k++) h.give(a[k].r); h.says(out); }},
    {"heat.air", [](const Args &a, Out &out) {
        Held h(a, 0);
        R u = a[10].r;
        flow(h, nullptr, u, [&] {
            // The glow as the difference of the fourth powers, over that of the temperatures.
            R t = h.kelvin();
            return ((t * t * t * t - u * u * u * u) / (t - u) * a[14].r * sigma() + a[13].r) * a[12].r;
        }, a[11].r);
        h.says(out);
    }},
    {"heat.touch", [](const Args &a, Out &out) {
        Held h(a, 1), g(a, 13);
        R face = R(least(a[11].q, a[23].q)) / R(6);
        R way = R(2) * face / (Sqrt(a[11].r / R(6)) / a[12].r + Sqrt(a[23].r / R(6)) / a[24].r);
        flow(h, &g, R(0), [&] { return way; }, a[0].r);
        h.says(out); g.says(out);
    }},
    {"heat.cube", [](const Args &a, Out &out) { R x, volume = a[0].r / a[1].r; mpfr_cbrt(x.v, volume.v, MPFR_RNDN); out(R(6) * x * x); }},
    {"heat.kelvin", [](const Args &a, Out &out) { out(Q(a[0].q + dec("27315", "100"))); }},
    {"heat.celsius", [](const Args &a, Out &out) { out(Q(a[0].q - dec("27315", "100"))); }},
    {"npc.fade", [](const Args &a, Out &out) {
        // Step by step.
        R m = a[0].r;
        for (size_t k = 2; k < a.size() && a[1].q > 0; k++) if (a[k].q > 0) m = m / Exp2(R(Q(a[k].q / a[1].q)));
        out(m);
    }},
    {"mind.decision_time", [](const Args &a, Out &out) { R l; mpfr_log2(l.v, R(a[0].q).v, MPFR_RNDN); out(l * a[1].r); }},
    {"mind.movement_time", [](const Args &a, Out &out) {
        // By how much it is more, where that is little.
        R l, more(Q((2 * a[0].q - a[1].q) / a[1].q));
        mpfr_log1p(l.v, more.v, MPFR_RNDN);
        R two; mpfr_const_log2(two.v, MPFR_RNDN);
        out(l / two);
    }},
    {"mind.retention", [](const Args &a, Out &out) {
        Q x = a[0].q / a[1].q;
        out(x > 5000 ? R(0) : R(1) / Exp(R(x)));     // so little is nothing, and GMP has no room for it
    }},
    {"drive.need", [](const Args &a, Out &out) {
        // In seconds of what makes it whole.
        Q whole = 3600 * a[1].q, at = a[0].q * whole;
        for (size_t k = 3; k < a.size() && whole > 0; k++) { at += a[2].i * a[k].q; at = at < 0 ? Q(0) : at > whole ? whole : at; }
        out(whole > 0 ? Q(at / whole) : a[0].q);
    }},
    {"drive.fear", [](const Args &a, Out &out) {
        R two, far, rest; mpfr_const_log2(two.v, MPFR_RNDN);
        R x = a[6].r - a[3].r, y = a[7].r - a[4].r, z = a[8].r - a[5].r;
        mpfr_hypot(far.v, x.v, y.v, MPFR_RNDN); mpfr_hypot(far.v, far.v, z.v, MPFR_RNDN);
        R fades = a[0].r * Exp(-(two * a[1].r / R(25))), near = (a[2].r - far) / a[2].r;
        // Squares tell more exactly whether it is noticed at all.
        Q dx = a[6].q - a[3].q, dy = a[7].q - a[4].q, dz = a[8].q - a[5].q;
        out(dx * dx + dy * dy + dz * dz < a[2].q * a[2].q && fades < near ? near : fades);
    }},
    {"drive.strongest", [](const Args &a, Out &out) {
        long best = -1;
        Q most(0);
        for (int k = 0; k < 9; k++) if (5 * a[k].q >= 1) {
            Q pull = a[k].q * a[9 + k].q;
            if (pull > most || (pull == most && pull > 0 && k == a[18].i)) { best = k; most = pull; }
        }
        out.i(best);
    }},
    {"germs.count", [](const Args &a, Out &out) {
        // Step by step, by how many there are for each place that is left: that goes on as e^x.
        R n = a[0].r;
        for (size_t k = 3; k < a.size(); k++) {
            R x = R(Q(a[1].q * a[k].q / 3600));
            if (a[1].q < 0) { n = n * Exp(x); continue; }
            if (a[0].q == a[2].q) continue;
            R odds = n / (a[2].r - n) * Exp(x);
            n = a[2].r * odds / (R(1) + odds);
        }
        out(n);
    }},
    {"germs.rate", [](const Args &a, Out &out) { R two; mpfr_const_log2(two.v, MPFR_RNDN); out(two / a[0].r); }},
    {"decay.activity", [](const Args &a, Out &out) {
        R left = a[0].r;
        Q all = 0;
        for (size_t k = 2; k < a.size(); k++) { all += a[k].q / a[1].q; if (all <= 5000) left = left * Exp2(R(Q(-a[k].q / a[1].q))); }
        out(all > 5000 ? R(0) : left);               // so little is nothing, and GMP has no room for it
    }},
    {"plant.light", [](const Args &a, Out &out) {
        // What has come since the beginning of the first year, at the end and at the beginning.
        Q from = a[1].q - 1 + a[2].q / 86400;
        out(Q(light_until(from + a[3].q / 86400, a[0].r) - light_until(from, a[0].r)));
    }},
    {"plant.rate", [](const Args &a, Out &out) { out((Ln(R(9)) + Ln(R(11)) + Ln(R(19))) / (a[0].r * a[1].r)); }},
    {"plant.height", [](const Args &a, Out &out) {
        // By what is still missing, which gets less as e^-x for each metre that is there.
        Q wet = a[3].q * 25 / 14, days = 0;
        if (wet > 1) wet = 1;
        if (wet < 0) wet = 0;
        for (size_t k = 4; k < a.size(); k++) days += a[k].q;
        R missing = (a[0].r - a[1].r) / a[1].r / Exp(R(Q(a[2].q * wet * days)));
        out(a[0].r / (R(1) + missing));
    }},
    {"plant.tree_rate", [](const Args &a, Out &out) {
        R root = Exp((Ln(R(19)) - Ln(R(20))) / a[2].r);
        out(R(Q(0)) - Ln(R(1) - root) / (a[0].r * a[1].r));
    }},
    {"plant.tree", [](const Args &a, Out &out) {
        // The root of the height goes towards that of the greatest one, by e^-x of what is between them.
        Q wet = a[3].q * 25 / 14, days = 0;
        if (wet > 1) wet = 1;
        if (wet < 0) wet = 0;
        for (size_t k = 5; k < a.size(); k++) days += a[k].q;
        R left = Exp(R(Q(-(a[2].q * wet * days))));
        R root = Exp(Ln(a[0].r) / a[4].r), was = Exp(Ln(a[1].r) / a[4].r);
        out(Exp(Ln(was * left + root * (R(1) - left)) * a[4].r));
    }},
    {"plant.shown", [](const Args &a, Out &out) { out(Q(a[1].q / a[2].q * a[0].q)); }},
    {"runner.effort", [](const Args &a, Out &out) {
        // In millilitres of oxygen, of 20.1 J each, as the paper has it first, and rest in calories.
        if (a[1].q == 0 && a[2].q <= 0) { out(Q(1)); return; }
        R m = Ln(a[0].r), v = R(Q(a[1].q / a[3].q)), up = R(a[2].q > 0 ? Q(a[2].q / a[3].q) : Q(0));
        R rest = R(Q(70 * 4184)) / R(Q(24 * 3600));
        R e = (R(Q(107, 10)) * v / Exp(m * R(Q(66, 1000))) + R(Q(603, 100)) / Exp(m * R(Q(53, 1000))) + R(dec("980665", "25000")) * up * Exp(m / R(4))) / rest;
        out(R(1) < e ? e : R(1));
    }},
    {"runner.tired", [](const Args &a, Out &out) {
        R quick = a[0].r, two; mpfr_const_log2(two.v, MPFR_RNDN);
        R lasts = a[1].r;
        for (size_t k = 2; k + 1 < a.size(); k += 2) {
            // Half of what is missing to where it goes is gone after so many minutes.
            Q above = a[k].q > 6 ? Q(a[k].q - 6) : Q(0);
            R way = two * R(2) + R(Q(above / 4)), t = R(Q(a[k + 1].q / 60)), goal = two * R(2) / way;
            quick = quick * Exp(-(way * t)) - goal * Expm1(-(way * t));
            Q used = (60 * (a[k].q - 1) + 25 * above * above - (2 * a[k].q <= 3 ? 100 : 0)) / 100000;
            lasts = lasts - R(used) * t;
            if (lasts < R(0)) lasts = R(0);
            if (R(1) < lasts) lasts = R(1);
        }
        out(R(1) - (quick < lasts ? quick : lasts));
    }},
    {"planet.place", [](const Args &a, Out &out) {
        // Radians are added up, and not turns.
        Q all = 0;
        for (size_t k = 5; k < a.size(); k++) all += a[k].q;
        R start = mean_of(a[3].r, a[1].q), gone = R(2) * Pi() * R(Q(all / a[4].q));
        Ellipse at = ellipse(a[0].q, a[1].q, start + gone);
        R x = at.distance * Cos(at.angle), y = at.distance * Sin(at.angle);
        out(clean(x));
        out(clean(y * Sin(a[2].r)));
        out(clean(-(y * Cos(a[2].r))));
        out(clean(at.angle));
    }},
    {"planet.period", [](const Args &a, Out &out) {
        // By how many radians it goes in a second.
        R way = Sqrt(R(Q(dec("667430", "10000000000000000") * (a[1].q + a[2].q))) / Pow(a[0].r, R(3)));
        out(R(2) * Pi() / way);
    }},
    {"sky.sun", [](const Args &a, Out &out) {
        // By sums of angles in place of products of sines.
        Q days = a[1].q - 1 + a[2].q / 86400;
        R f = degrees(a[0].q), d = sun_north(days) * Pi() / R(180), h = R(Q(2 * days - 1)) * Pi();
        R wide = (Cos(d - h) + Cos(d + h)) / R(2);
        out(clean((Sin(d - h) - Sin(d + h)) / R(2)));
        out(clean((Cos(f - d) - Cos(f + d)) / R(2) + Cos(f) * wide));
        out(clean(Sin(f) * wide - (Sin(f + d) - Sin(f - d)) / R(2)));
    }},
    {"sky.light", [](const Args &a, Out &out) {
        if (a[0].q <= 0) { out(Q(0)); return; }
        Q n = part(a[1].q);
        R low; mpfr_asin(low.v, a[0].r.v, MPFR_RNDN);          // its height, of which the zenith angle is what is missing to 90
        R air = R(1) / (a[0].r + R(Q(50572, 100000)) / Pow(R(Q(607995, 100000)) + low * R(180) / Pi(), R(Q(16364, 10000))));
        R through = Exp(Ln(R(Q(7, 10))) * (Exp(Ln(air) * R(Q(678, 1000))) - R(1)));
        out(R(least(a[0].q * 10000 / 93, 1)) * through * cloudy(n) * R(Q((220 - 198 * n) / (220 - 10 * n))));
    }},
    {"sky.color", [](const Args &a, Out &out) {
        Q day = part((10 * a[0].q + 1) / 3), n = part(a[1].q);
        const int of[3][3] = {{10, 250, 550}, {10, 450, 570}, {15, 800, 600}};
        for (auto &c : of) out(Q(((1 - day) * c[0] + day * ((1 - n) * c[1] + n * c[2])) / 1000));
        out(Q((3 + 32 * day) / 100));
    }},
    {"weather.temperature", [](const Args &a, Out &out) {
        Q then = a[2].q - 1, now = then + a[3].q / 86400, n = part(a[4].q);
        R f = degrees(a[1].q), d = sun_north(now) * Pi() / R(180);
        auto year = [](const Q &x) { return R(Q(2 * (x - 200) / 365)) * Pi(); };
        // The difference of two cosines as a product of sines.
        R more = R(-27) * Sin(f) * Sin((year(now) + year(then)) / R(2)) * Sin((year(now) - year(then)) / R(2));
        R noon = Cos(f - d), midnight = -Cos(f + d);
        if (noon < R(0)) noon = R(0);
        if (midnight < R(0)) midnight = R(0);
        R span = R(Q(dec("785977500", "1000000") * 21600 / 1231125 * (1 - n / 2))) * cloudy(n) * (noon - midnight);
        R warm = a[0].r + clean(more) - span / R(2) * Cos(R(Q(2 * now - Q(1, 4))) * Pi());
        out(warm < R(0) ? R(0) : warm);                                           // nothing is colder
    }},
    {"weather.change", [](const Args &a, Out &out) {
        // Piece by piece, each as wide as the time and as high as in its middle.
        Q now = 0, sum = 0, long_ = most(a[2].q, 0) * 3600;
        auto at = [&](const Q &t) { return t >= long_ ? a[1].q : Q((a[0].q * (long_ - t) + a[1].q * t) / long_); };
        for (size_t k = 3; k < a.size(); k++) {
            Q to = now + a[k].q, bend = least(most(long_, now), to);
            if (bend > now) sum += (bend - now) * at((now + bend) / 2);
            sum += (to - bend) * a[1].q;
            now = to;
        }
        out(at(now));
        out(Q(sum / 3600));
    }},
    {"weather.here", [](const Args &a, Out &out) {
        // From the inside to the outside: what a climate leaves is for the wider ones.
        std::vector<size_t> rows;
        for (size_t k = 4; k < a.size(); k += 5) rows.push_back(k);
        std::stable_sort(rows.begin(), rows.end(), [&](size_t i, size_t j) {
            const Q &x = a[i + 3].q, &y = a[j + 3].q;
            return x > 0 && (y <= 0 || x < y);
        });
        // Of two that are as wide the later one is further in.
        for (size_t i = 0; i < rows.size();) {
            size_t j = i;
            auto wide = [&](size_t k) { return a[rows[k] + 3].q > 0 ? a[rows[k] + 3].q : Q(0); };
            while (j < rows.size() && wide(j) == wide(i)) j++;
            std::reverse(rows.begin() + i, rows.begin() + j);
            i = j;
        }
        R sum, left(1);
        for (size_t k : rows) {
            R part(1);
            if (a[k + 3].q > 0) {
                Q far = 0;
                for (int i = 0; i < 3; i++) far += (a[i].q - a[k + i].q) * (a[i].q - a[k + i].q);
                Q whole = a[k + 3].q * 4 / 5;
                if (far >= a[k + 3].q * a[k + 3].q) part = R(0);
                else if (far > whole * whole) part = (a[k + 3].r - Sqrt(R(far))) / R(Q(a[k + 3].q / 5));
            }
            sum = sum + left * part * a[k + 4].r;
            left = left * (R(1) - part);
        }
        out(sum + left * a[3].r);
    }},
    {"weather.wind", [](const Args &a, Out &out) { out(a[0].r * Sin(a[1].r + Pi())); out(-(a[0].r * Cos(a[1].r + Pi()))); }},
    {"weather.way", [](const Args &a, Out &out) {
        R speed; mpfr_hypot(speed.v, a[0].r.v, a[1].r.v, MPFR_RNDN);
        out(speed);
        if (zero(speed)) { out(Q(0)); return; }
        // By the angle to where it blows, from the south, clockwise from above.
        R way; mpfr_acos(way.v, R(a[1].r / speed).v, MPFR_RNDN);
        out(clean(a[0].q > 0 ? R(2) * Pi() - way : way));
    }},
    {"weather.push", [](const Args &a, Out &out) {
        // By the speed, of which 1 / (1/v + k t) is left.
        R v = Sqrt(R(Q(a[2].q * a[2].q + a[3].q * a[3].q + a[4].q * a[4].q)));
        for (int k = 2; k < 5; k++) {
            if (zero(v)) { out(Q(0)); continue; }
            R left = R(1) / (R(1) / v + R(Q(Q(1225, 2000) * a[1].q * a[5].q / a[0].q)));
            out((left - v) * a[k].r / v);
        }
    }},
    {"weather.water", [](const Args &a, Out &out) {
        Q water = a[0].q;
        for (size_t k = 1; k < a.size(); k++) if (water < 1) water = least(Q(water + a[k].q / 150), 1);
        out(water);
    }},
    {"wear.blow", [](const Args &a, Out &out) {
        // By the force, as Popov, Hess and Willert have it (equations 2.36 and 2.24), and the angle under which its disc is seen.
        auto own = [](const Q &x) { return x == 0 ? Q(0) : Q(1 / x); };
        R e = R(1) / R(Q((1 - a[1].q * a[1].q) / a[0].q + (1 - a[6].q * a[6].q) * own(a[5].q)));
        R m = R(1) / R(Q(own(a[4].q) + own(a[8].q))), r = R(1) / R(Q(own(a[3].q) + own(a[7].q))), v = a[9].r;
        R force = Pow(R(125) / R(36) * e * e * r * m * m * m * v * v * v * v * v * v, R(Q(1, 5)));
        R disc = Pow(R(3) * force * r / (R(4) * e), R(Q(1, 3))), c = a[2].r / Sqrt(disc * disc + a[2].r * a[2].r);
        out(force / (Pi() * disc * disc) * (R(1) - c) * (R(1) + c + c * c));
    }},
    {"wear.damage", [](const Args &a, Out &out) {
        R sum;
        for (size_t k = 2; k < a.size(); k++) {
            Q part = abs(a[k].q) / a[0].q;
            if (part * 10 >= 1) sum = sum + (part >= 1 ? R(1) : Pow(R(part), R(a[1].i)));
        }
        out(sum);
    }},
    {"wings.force", [](const Args &a, Out &out) {
        // By the angle between the wing and the air, and with the numbers of Viterna as they are in NREL's CCBlade.
        R u = a[6].r, v = a[7].r, au = u, av = v, alpha, stall = a[4].r, ratio = a[2].r;
        mpfr_abs(au.v, u.v, MPFR_RNDN); mpfr_abs(av.v, v.v, MPFR_RNDN);
        mpfr_atan2(alpha.v, av.v, au.v, MPFR_RNDN);
        bool ends = a[2].q > 0, drags = ends && a[3].q > 0;
        R slope = ends ? R(2) * Pi() / (R(2) / ratio + Sqrt(R(1) + R(4) / (ratio * ratio))) : R(2) * Pi();
        auto cd = [&](const R &cl) { return drags ? a[1].r + cl * cl / (Pi() * a[3].r * ratio) : a[1].r; };
        R cl, d;
        if (a[4].q <= 0 || a[4].q >= Q(3, 2) || alpha <= stall) { cl = slope * Sin(alpha); d = cd(cl); }
        else {
            R most = R(ends ? least(Q(111, 100) + Q(18, 1000) * a[2].q, Q(201, 100)) : Q(111, 100));
            R cls = slope * Sin(stall), s2 = Sin(stall), c2 = Cos(stall);
            R a2 = (cls - most / R(2) * Sin(R(2) * stall)) * s2 / (c2 * c2), b2 = (cd(cls) - most * s2 * s2) / c2;
            cl = most / R(2) * Sin(R(2) * alpha) + a2 * Cos(alpha) * Cos(alpha) / Sin(alpha);
            d = most * Sin(alpha) * Sin(alpha) + b2 * Cos(alpha);
        }
        // Lift stands on the way of the wing, drag is against it: seen in the quarter where both speeds are 0 or more.
        R push = a[5].r * a[0].r * (u * u + v * v) / R(2);
        R front = (cl * Sin(alpha) - d * Cos(alpha)) * push, above = -(cl * Cos(alpha) + d * Sin(alpha)) * push;
        out(a[6].q < 0 ? -front : front); out(a[7].q < 0 ? -above : above);
    }},
    {"wings.radians", [](const Args &a, Out &out) { out(a[0].r / R(180) * Pi()); }},
    {"wings.degrees", [](const Args &a, Out &out) { out(a[0].r / (Pi() / R(180))); }},
    {"plant.mature", [](const Args &a, Out &out) { for (long n : {1, 5, 3}) out(Q(a[0].q * n / 10)); }},
    {"plant.total_mass", [](const Args &a, Out &out) { Q above = a[1].q + a[0].q; out(above); out(Q(a[2].q + above)); }},
    {"physics.debug_shape", [](const Args &a, Out &out) {
        // The offset as an angle of its own that the body's turn is added to.
        R far = Sqrt(a[4].r * a[4].r + a[5].r * a[5].r), at;
        mpfr_atan2(at.v, a[5].r.v, a[4].r.v, MPFR_RNDN);
        out(a[0].r + far * Cos(at + a[3].r));
        out(a[1].r + far * Sin(at + a[3].r));
        out(Q(a[2].q + a[6].q));
    }},
    {"physics.scene_body", [](const Args &a, Out &out) {
        Climbed e = climbed(a);
        V &at = e.at, &size = e.size;
        std::vector<V> &axis = e.axis;
        bool *other = e.other;
        for (int k = 0; k < 3; k++) for (int i = 0; i < 2; i++) if (gone(axis[k][i], size[k])) axis[k][i] = R(0);
        const V &right = axis[0], &high = axis[1];
        R turn;
        if (!zero(high[0]) || !zero(high[1])) {
            // How far the upright axis is from upright.
            if (other[1]) mpfr_atan2(turn.v, high[0].v, (-high[1]).v, MPFR_RNDN); else mpfr_atan2(turn.v, (-high[0]).v, high[1].v, MPFR_RNDN);
            R way = right[0] * high[1] - right[1] * high[0];
            if (!gone(way, size[0] * size[1])) other[0] = other[1] ^ (way < R(0));
        } else if (!zero(right[0]) || !zero(right[1])) {
            if (other[0]) mpfr_atan2(turn.v, (-right[1]).v, (-right[0]).v, MPFR_RNDN); else mpfr_atan2(turn.v, right[1].v, right[0].v, MPFR_RNDN);
        }
        if (zero(turn - Pi()) || zero(turn + Pi())) turn = Pi();     // -0 upright on its head is the same as 0
        for (auto &x : at) out(x);
        out(turn);
        for (int k = 0; k < 3; k++) out(other[k] ? -size[k] : size[k]);
    }},
    {"physics.shown", [](const Args &a, Out &out) {
        Climbed up = under(a, 13);
        V place = part_way(a, 0, 4, a[8].r, 4), own = {a[9].r, a[10].r, a[11].r, a[12].r};
        for (auto &x : seen_there({place[0], place[1], place[2]}, up)) out(x);
        if (zero(own[0]) && zero(own[1])) own = {R(0), R(0), R(0), R(1)};
        // Its own upright axis or the one to the right, and where that is to be, as an angle each.
        V u = {own[0], own[1], own[2]}, axis = swung({R(0), R(1), R(0)}, u, own[3]);
        int which = 1;
        if (gone(axis[0], R(1)) && gone(axis[1], R(1))) { which = 0; axis = swung({R(1), R(0), R(0)}, u, own[3]); }
        V goal = which ? V{-Sin(place[3]), Cos(place[3])} : V{Cos(place[3]), Sin(place[3])}, there;
        const V &deep = up.axis[2];
        bool stays = !gone(axis[2], R(1)) && !(gone(deep[0], up.size[2]) && gone(deep[1], up.size[2]));
        if (stays || !eliminated({{up.axis[0][0], up.axis[1][0]}, {up.axis[0][1], up.axis[1][1]}}, goal, there)) {
            for (int k = 9; k < 13; k++) out(a[k].r);
            return;
        }
        if (up.other[which]) there = along(there, R(-1));
        R from, to;
        mpfr_atan2(from.v, axis[1].v, axis[0].v, MPFR_RNDN);
        mpfr_atan2(to.v, there[1].v, there[0].v, MPFR_RNDN);
        R turn = to - from;
        if (gone(turn, R(4))) turn = R(0);
        if (Pi() < turn && !gone(turn - Pi(), R(4))) turn = turn - R(2) * Pi();
        if (turn <= -Pi() || gone(turn + Pi(), R(4))) turn = turn + R(2) * Pi();
        // The turn around z after its own.
        R s = Sin(turn / R(2)), c = Cos(turn / R(2)), far = Sqrt(dot(own, own));
        for (auto &x : V{c * own[0] - s * own[1], c * own[1] + s * own[0], c * own[2] + s * own[3], c * own[3] - s * own[2]}) out(gone(x, far) ? R(0) : x / far);
    }},
    {"physics3.shown", [](const Args &a, Out &out) {
        Climbed up = under(a, 15);
        for (auto &x : seen_there(part_way(a, 0, 7, a[14].r, 3), up)) out(x);
        V first = {a[3].r, a[4].r, a[5].r, a[6].r}, last = {a[10].r, a[11].r, a[12].r, a[13].r};
        if (dot(first, last) < R(0)) last = along(last, R(-1));
        V q = minus(along(first, R(1) - a[14].r), along(last, -a[14].r));
        // Where that turn brings the world's axes, and how what it hangs on sees them without any size: a turn's own inverse is the
        // matrix read the other way. Out of that the quaternion, as for a body of a scene.
        Args b(a.begin() + 15, a.end()), none(10);
        for (size_t k = 0; k < 10; k++) { none[k].q = Q(k < 7 ? 0 : 1); none[k].r = R(none[k].q); none[k].i = 0; }
        none.insert(none.end(), b.begin(), b.end());
        std::vector<V> above = turned_axes(none), m(3, V(3));
        for (int c = 0; c < 3; c++) {
            V e(3);
            e[c] = R(1);
            e = swung(e, {q[0], q[1], q[2]}, q[3]);
            // What is mirrored is so on both sides of its own turn.
            for (int r = 0; r < 3; r++) m[c][r] = up.other[c] != up.other[r] ? -dot(above[r], e) : dot(above[r], e);
        }
        R square[4] = {R(1) + m[0][0] - m[1][1] - m[2][2], R(1) - m[0][0] + m[1][1] - m[2][2], R(1) - m[0][0] - m[1][1] + m[2][2], R(1) + m[0][0] + m[1][1] + m[2][2]};
        int top = 0;
        for (int k = 1; k < 4; k++) if (square[top] < square[k]) top = k;
        R far = Sqrt(square[top]);
        V o(4);
        V twice = {(m[1][2] - m[2][1]) / far, (m[2][0] - m[0][2]) / far, (m[0][1] - m[1][0]) / far};
        for (int k = 0; k < 3; k++) o[k] = k == top ? far : top == 3 ? twice[k] : (m[k][top] + m[top][k]) / far;
        o[3] = top == 3 ? far : twice[top];
        int way = 0;
        for (int k : {3, 0, 1, 2}) { if (gone(o[k], R(2))) o[k] = R(0); if (!way && !zero(o[k])) way = o[k] < R(0) ? -1 : 1; }
        for (auto &x : o) out(R(way) * x / R(2));
    }},
    {"follow.trail", [](const Args &a, Out &out) {
        // Which way it is turned as a direction, which is turned on by the angle between two of them, and the picture out of the
        // matrix of a camera that looks back at the middle.
        R dt = R(1) / R(60), far = a[0].r, high = a[1].r;
        mpfr_set_d(dt.v, 1.0 / 60.0, MPFR_RNDN);
        auto left = [&](const R &half) { return R(0) < half ? Exp2(-(dt / half)) : R(0); };
        auto angle = [](const V &p, const V &q) { R o; R up = p[1] * q[0] - p[0] * q[1], on = p[0] * q[0] + p[1] * q[1]; mpfr_atan2(o.v, up.v, on.v, MPFR_RNDN); return o; };  // from p to q
        auto on = [](const V &p, const R &by) { R s = Sin(by), c = Cos(by); return V{p[0] * c + p[1] * s, p[1] * c - p[0] * s}; };
        V mid, old, way, before;                         // the ways as (sine, cosine)
        for (size_t k = 7; k + 7 <= a.size(); k += 7) {
            V goal = three(a, k), x = swung({R(1), R(0), R(0)}, three(a, k + 3), a[k + 6].r), to = {-x[2], x[0]};
            R size = Sqrt(dot(to, to));
            to = gone(size, R(1)) ? (way.empty() ? V{R(0), R(1)} : way) : along(to, R(1) / size);
            if (mid.empty()) { mid = old = goal; way = before = to; continue; }
            old = mid; before = way;
            R l = left(a[2].r), h = a[3].r < R(0) ? l : left(a[3].r);
            for (int i = 0; i < 3; i++) { const R &r = i == 1 ? h : l; mid[i] = (R(1) - r) * goal[i] + r * mid[i]; }
            way = on(way, angle(way, to) * (R(1) - left(a[4].r)));
            V arm = {way[0] * far, high, way[1] * far}, e = minus(mid, goal), whole = minus(arm, along(e, R(-1)));
            R limit = a[5].r;
            if (R(0) < limit && limit * limit < dot(whole, whole)) {
                // By halving: how much of it may be left.
                R low(0), top(1);
                if (limit * limit <= dot(arm, arm)) top = R(0);
                for (int i = 0; i < 4000 && !zero(top); i++) {
                    R m = (low + top) / R(2);
                    V p = minus(arm, along(e, -m));
                    if (dot(p, p) <= limit * limit) low = m; else top = m;
                }
                mid = minus(goal, along(e, -low));
            }
        }
        R part = a[6].r;
        V at = minus(along(old, R(1) - part), along(mid, -part));
        way = on(before, angle(before, way) * part);
        V arm = {way[0] * far, high, way[1] * far}, eye = minus(at, along(arm, R(-1)));
        for (auto &x : eye) out(x);
        M m = view(eye, at, {R(0), R(1), R(0)});           // its rows are the camera's right, up and back
        R t[4] = {R(1) + m[0][0] - m[1][1] - m[2][2], R(1) - m[0][0] + m[1][1] - m[2][2], R(1) - m[0][0] - m[1][1] + m[2][2], R(1) + m[0][0] + m[1][1] + m[2][2]};
        int top = 0;
        for (int k = 1; k < 4; k++) if (t[top] < t[k]) top = k;
        R s = Sqrt(t[top]);
        V q(4), twice = {(m[1][2] - m[2][1]) / s, (m[2][0] - m[0][2]) / s, (m[0][1] - m[1][0]) / s};
        for (int k = 0; k < 3; k++) q[k] = k == top ? s : top == 3 ? twice[k] : (m[k][top] + m[top][k]) / s;
        q[3] = top == 3 ? s : twice[top];
        R sense = q[3] < R(0) ? R(-1) : R(1);
        for (auto &x : q) out(gone(x, R(2)) ? R(0) : sense * x / R(2));
    }},
    {"physics3.outline", [](const Args &a, Out &out) {
        V o = swung(three(a, 7), three(a, 3), a[6].r);
        for (int k = 0; k < 3; k++) out(a[k].r + o[k]);
    }},
    {"physics3.unit", [](const Args &a, Out &out) {
        R far; for (auto &x : a) mpfr_hypot(far.v, far.v, x.r.v, MPFR_RNDN);
        for (auto &x : a) out(x.r / far);
    }},
    {"physics3.scene_body", [](const Args &a, Out &out) {
        Climbed e = climbed(a);
        for (auto &x : e.at) out(x);
        // The turn out of its matrix (Shepperd, 1978): the largest of the four numbers first, as the root of what the diagonal
        // says of its square, and the others by the sums and differences beside the diagonal.
        std::vector<V> m = turned_axes(a);                           // m[column][row]
        R square[4] = {R(1) + m[0][0] - m[1][1] - m[2][2], R(1) - m[0][0] + m[1][1] - m[2][2], R(1) - m[0][0] - m[1][1] + m[2][2], R(1) + m[0][0] + m[1][1] + m[2][2]};
        int top = 0;
        for (int k = 1; k < 4; k++) if (square[top] < square[k]) top = k;
        R far = Sqrt(square[top]);
        V q(4);
        auto plus = [&](int i, int j) { return (m[i][j] + m[j][i]) / far; };
        auto less = [&](int i, int j) { return (m[i][j] - m[j][i]) / far; };       // twice w times the third
        V twice = {less(1, 2), less(2, 0), less(0, 1)};
        for (int k = 0; k < 3; k++) q[k] = k == top ? far : top == 3 ? twice[k] : plus(k, top);
        q[3] = top == 3 ? far : twice[top];
        int way = 0;
        for (int k : {3, 0, 1, 2}) { if (gone(q[k], R(2))) q[k] = R(0); if (!way && !zero(q[k])) way = q[k] < R(0) ? -1 : 1; }
        for (auto &x : q) out(R(way) * x / R(2));
        for (int k = 0; k < 3; k++) out(e.other[k] ? -e.size[k] : e.size[k]);
    }},
};

int main() {
    mpfr_set_emin(mpfr_get_emin_min());
    mpfr_set_emax(mpfr_get_emax_max());
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream in(line);
        std::string name, word;
        in >> name;
        Args args;
        while (in >> word) {
            Arg a;
            a.i = 0;
            if (word[0] == 's') {
                a.s = word.substr(2);
            } else if (word[0] == 'i') {
                a.i = std::stol(word.substr(2));
                a.q = Q(a.i);
                a.r = R(a.i);
            } else if (word[0] == 'f') {
                uint32_t b = uint32_t(std::stoul(word.substr(2), nullptr, 16));
                float x;
                std::memcpy(&x, &b, 4);
                mpfr_set_flt(a.r.v, x, MPFR_RNDN);
                a.q = Q(double(x));
            } else {
                uint64_t b = std::stoull(word.substr(2), nullptr, 16);
                double x;
                std::memcpy(&x, &b, 8);
                mpfr_set_d(a.r.v, x, MPFR_RNDN);
                a.q = Q(x);
            }
            args.push_back(a);
        }
        auto w = WORK.find(name);
        if (w == WORK.end()) { std::cout << "missing\n"; continue; }
        Out out;
        w->second(args, out);
        std::cout << out.s.str() << '\n';
    }
}
