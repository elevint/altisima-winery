// Static stand-in for the WordPress Age Gate plugin's REST endpoint
// (/wp-json/age-gate/v3/check, plus the admin-ajax fallback). The mirrored
// pages ship the plugin's real client JS, which serializes the form and
// expects a 200 response whose body carries the verdict — axios treats any
// non-2xx as a network failure and shows the generic error.
const MINIMUM_AGE = 21;
const REMEMBER_DAYS = 30;

function pick(source, key) {
  if (!source) return undefined;
  const v = source[`age_gate[${key}]`] ?? source.age_gate?.[key];
  return Array.isArray(v) ? v[0] : v;
}

export default function handler(req, res) {
  const source = req.method === 'POST' ? { ...req.query, ...req.body } : req.query;

  const m = parseInt(pick(source, 'm'), 10);
  const d = parseInt(pick(source, 'd'), 10);
  const y = parseInt(pick(source, 'y'), 10);
  const remember = pick(source, 'remember') === '1';

  res.setHeader('Cache-Control', 'no-store');

  const now = new Date();
  const validDate =
    Number.isInteger(m) && Number.isInteger(d) && Number.isInteger(y) &&
    y >= 1900 && y <= now.getUTCFullYear() &&
    m >= 1 && m <= 12 && d >= 1 && d <= 31 &&
    new Date(Date.UTC(y, m - 1, d)).getUTCDate() === d;

  if (!validDate) {
    return res.status(200).json({
      status: false,
      errors: { generic: 'An error occurred, please try again' },
      redirect: null,
      values: {},
      set_cookie: false,
    });
  }

  let age = now.getUTCFullYear() - y;
  const beforeBirthday =
    now.getUTCMonth() + 1 < m || (now.getUTCMonth() + 1 === m && now.getUTCDate() < d);
  if (beforeBirthday) age -= 1;

  if (age < MINIMUM_AGE) {
    return res.status(200).json({
      status: false,
      errors: { age: 'You are not old enough to view this content' },
      redirect: null,
      values: {},
      set_cookie: true,
    });
  }

  const body = {
    status: true,
    errors: [],
    redirect: null,
    values: {},
    set_cookie: true,
    transition: null,
    data: { user_age: age },
  };
  if (remember) body.cookieLength = REMEMBER_DAYS;
  return res.status(200).json(body);
}
