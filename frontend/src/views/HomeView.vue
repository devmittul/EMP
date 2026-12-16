<template>
  <div class="it-home">
    <AppNavbar />

    <main>
      <section class="hero">
        <div class="wrap hero__grid">
          <div>
            <h1 class="hero__title">From exam slot to signed-off result.</h1>
            <p class="hero__desc">
              Students book a seat, examiners mark against a rubric, and
              administrators publish the scores. All in one place.
            </p>
            <div class="actions">
              <template v-if="isAuthenticated">
                <router-link :to="dashboardPath" class="it-btn it-btn--secondary">
                  Go to {{ roleDisplayName }} dashboard
                </router-link>
                <router-link to="/login" class="it-btn btn-ghost">
                  Switch account
                </router-link>
              </template>
              <template v-else>
                <router-link to="/register" class="it-btn it-btn--secondary">
                  Create student account
                </router-link>
                <router-link to="/login" class="it-btn btn-ghost">Login</router-link>
              </template>
            </div>
          </div>

          <figure class="sheet">
            <figcaption class="sheet__head">
              <strong>Practical assessment</strong>
              <span>Sample result</span>
            </figcaption>
            <table class="sheet__table">
              <thead>
                <tr><th scope="col">Criterion</th><th scope="col">Marks</th></tr>
              </thead>
              <tbody>
                <tr v-for="item in rubric" :key="item.name">
                  <th scope="row">
                    {{ item.name }}
                    <span class="bar" aria-hidden="true">
                      <span :style="{ width: (item.score / item.max) * 100 + '%' }"></span>
                    </span>
                  </th>
                  <td>{{ item.score }} / {{ item.max }}</td>
                </tr>
              </tbody>
              <tfoot>
                <tr><th scope="row">Total</th><td>{{ total }} / {{ maxTotal }}</td></tr>
              </tfoot>
            </table>
            <span class="stamp">Published</span>
          </figure>
        </div>
      </section>

      <section class="section">
        <div class="wrap">
          <h2 class="heading">How an exam runs</h2>
          <ol class="timeline">
            <li v-for="step in steps" :key="step.title">
              <h3>{{ step.title }}</h3>
              <p>{{ step.description }}</p>
              <span class="who">{{ step.who }}</span>
            </li>
          </ol>
        </div>
      </section>

      <section class="section section--surface">
        <div class="wrap roles">
          <div>
            <h2 class="heading">What you can do</h2>
            <div class="switch" role="group" aria-label="Choose your role">
              <button
                v-for="(portal, i) in portals"
                :key="portal.role"
                type="button"
                :aria-pressed="active === i"
                @click="active = i"
              >
                {{ portal.role }}
              </button>
            </div>
          </div>

          <ul class="points" aria-live="polite">
            <li v-for="point in portals[active].points" :key="point">{{ point }}</li>
          </ul>
        </div>
      </section>

      <section class="section">
        <div class="wrap closing">
          <div>
            <h2 class="heading">Have an exam coming up?</h2>
            <p>Students can register here. Staff sign in with their institution account.</p>
          </div>
          <div class="actions">
            <template v-if="isAuthenticated">
              <router-link :to="dashboardPath" class="it-btn it-btn--primary">
                Go to {{ roleDisplayName }} dashboard
              </router-link>
              <router-link to="/login" class="it-btn it-btn--secondary">
                Switch account
              </router-link>
            </template>
            <template v-else>
              <router-link to="/register" class="it-btn it-btn--primary">
                Create student account
              </router-link>
              <router-link to="/login" class="it-btn it-btn--secondary">Login</router-link>
            </template>
          </div>
        </div>
      </section>
    </main>

    <AppFooter />
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import AppNavbar from '@/components/common/AppNavbar.vue'
import AppFooter from '@/components/common/AppFooter.vue'
import { isAuthenticated, currentUser } from '@/stores/auth'

const dashboardPath = computed(() => {
  const role = currentUser.value?.role
  if (role === 'admin') return '/admin/dashboard'
  if (role === 'examiner') return '/examiner/dashboard'
  if (role === 'student') return '/student/dashboard'
  return '/login'
})

const roleDisplayName = computed(() => {
  const role = currentUser.value?.role
  if (!role) return 'portal'
  return role
})

const active = ref(2)

const rubric = [
  { name: 'Concepts', score: 18, max: 20 },
  { name: 'Practical work', score: 24, max: 30 },
  { name: 'Viva', score: 16, max: 20 },
  { name: 'Written report', score: 25, max: 30 }
]
const total = rubric.reduce((sum, r) => sum + r.score, 0)
const maxTotal = rubric.reduce((sum, r) => sum + r.max, 0)

const steps = [
  { title: 'Set up', who: 'Admin', description: 'Create courses and exams, define rubrics and assign examiners.' },
  { title: 'Open slots', who: 'Examiner', description: 'Add time slots and seat limits within the exam window.' },
  { title: 'Book a seat', who: 'Student', description: 'Pick an open slot and see how many seats are left.' },
  { title: 'Mark', who: 'Examiner', description: 'Score each criterion and add remarks.' },
  { title: 'Publish', who: 'Admin', description: 'Release completed results to students.' }
]

const portals = [
  {
    role: 'Admin',
    points: [
      'Manage courses, examinations and weighted rubrics',
      'Onboard examiners and control booking windows',
      'Reschedule bookings and publish results'
    ]
  },
  {
    role: 'Examiner',
    points: [
      'Create and update time slots',
      'See who has booked each session',
      'Submit marks by criterion, with remarks'
    ]
  },
  {
    role: 'Student',
    points: [
      'Find exams by course or search',
      'Book or cancel eligible slots with live seat counts',
      'View published scores and export your history to CSV'
    ]
  }
]
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600&display=swap');

.it-home {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--it-bg);
  color: var(--it-text);
}
main { flex: 1; }
.wrap { max-width: 1120px; margin: 0 auto; }

h1, h2 { font-family: 'Source Serif 4', Georgia, serif; font-weight: 600; margin: 0; }

.hero {
  background:
    radial-gradient(circle at 82% 24%, rgba(255, 255, 255, 0.08), transparent 54%),
    var(--it-primary);
  color: var(--it-text-on-teal);
  padding: 76px 24px;
}
.hero__grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 64px;
  align-items: center;
}
.hero__title {
  color: inherit;
  font-size: clamp(36px, 5.5vw, 62px);
  line-height: 1.06;
  letter-spacing: -0.02em;
  text-wrap: balance;
}
.hero__desc {
  max-width: 46ch;
  margin: 20px 0 28px;
  font-size: 17px;
  line-height: 1.6;
  color: var(--it-text-on-teal-muted);
  text-wrap: pretty;
}
.actions { display: flex; flex-wrap: wrap; gap: 12px; }
.hero .it-btn { min-height: 44px; padding: 0 20px; font-weight: 600; }
.btn-ghost {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.45);
  color: var(--it-text-on-teal);
}
.btn-ghost:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.12);
  border-color: var(--it-text-on-teal);
  color: var(--it-text-on-teal);
}

/* Result sheet */
.sheet {
  position: relative;
  margin: 0;
  padding: 24px 24px 72px;
  background: var(--it-surface);
  color: var(--it-text);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 6px;
  box-shadow: 10px 10px 0 rgba(0, 0, 0, 0.22);
}
.sheet__head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 2px solid var(--it-text);
  font-size: 14px;
}
.sheet__head span, .sheet thead th { color: var(--it-text-secondary); }
.sheet__table { width: 100%; border-collapse: collapse; font-size: 14px; }
.sheet th, .sheet td {
  padding: 12px 0;
  border-bottom: 1px solid var(--it-border);
  text-align: left;
  font-weight: 500;
}
.sheet thead th {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.sheet tbody tr:last-child th,
.sheet tbody tr:last-child td {
  border-bottom: 2px solid var(--it-text);
}
.sheet td, .sheet thead th:last-child {
  text-align: right;
  padding-left: 16px;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.sheet tfoot th, .sheet tfoot td {
  padding-top: 16px;
  padding-bottom: 0;
  font-size: 20px;
  font-weight: 700;
  border: 0;
}
.bar {
  display: block;
  height: 4px;
  margin-top: 8px;
  background: var(--it-border);
  border-radius: 999px;
  overflow: hidden;
}
.bar span {
  display: block;
  height: 100%;
  background: var(--it-accent);
  border-radius: 999px;
}
.stamp {
  position: absolute;
  right: 24px;
  bottom: 18px;
  padding: 4px 14px;
  border: 3px double var(--it-primary);
  border-radius: 3px;
  color: var(--it-primary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  transform: rotate(-7deg);
}

/* Sections */
.section { padding: 64px 24px; }
.section--surface {
  background: var(--it-surface);
  border-block: 1px solid var(--it-border);
}
.heading { font-size: 30px; color: var(--it-text); }

.timeline {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  margin: 40px 0 0;
  padding: 0;
  list-style: none;
  counter-reset: step;
}
.timeline li {
  counter-increment: step;
  position: relative;
  padding-right: 20px;
}
.timeline li:last-child {
  padding-right: 0;
}
.timeline li::before {
  content: counter(step);
  position: relative;
  z-index: 1;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--it-primary);
  color: var(--it-text-on-teal);
  font-weight: 700;
}
.timeline li:not(:last-child)::after {
  content: '';
  position: absolute;
  top: 17px;
  left: 36px;
  right: 0;
  height: 2px;
  background: var(--it-border);
}
.timeline h3 { margin: 16px 0 8px; font-size: 17px; }
.timeline p { margin: 0 0 8px; font-size: 14px; line-height: 1.6; color: var(--it-text-secondary); }
.who { font-size: 13px; font-weight: 600; color: var(--it-primary); }

.roles { display: grid; grid-template-columns: 1fr 1.3fr; gap: 48px; }
.switch { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 24px; }
.switch button {
  padding: 10px 20px;
  border: 1px solid var(--it-border);
  border-radius: var(--it-radius);
  background: transparent;
  color: var(--it-text);
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}
.switch button:hover:not([aria-pressed='true']) {
  background: var(--it-bg);
  border-color: var(--it-border-strong);
}
.switch button[aria-pressed='true'] {
  background: var(--it-primary);
  border-color: var(--it-primary);
  color: var(--it-text-on-teal);
}
.switch button:focus-visible { outline: 3px solid var(--it-accent); outline-offset: 2px; }
.points { margin: 0; padding: 0; list-style: none; }
.points li {
  position: relative;
  padding: 18px 0 18px 20px;
  border-bottom: 1px solid var(--it-border);
  font-size: 17px;
  line-height: 1.5;
}
.points li::before {
  content: '';
  position: absolute;
  left: 0;
  top: 27px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--it-accent);
}
.points li:last-child {
  border-bottom: 0;
}

.closing {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 24px;
}
.closing p { margin: 8px 0 0; color: var(--it-text-secondary); }

@media (max-width: 991px) {
  .hero__grid, .roles { grid-template-columns: 1fr; gap: 40px; }
  .timeline { grid-template-columns: 1fr; gap: 24px; }
  .timeline li { padding-left: 56px; padding-right: 0; }
  .timeline li::before { position: absolute; left: 0; top: 0; }
  .timeline li:not(:last-child)::after {
    top: 36px;
    bottom: -24px;
    left: 17px;
    right: auto;
    width: 2px;
    height: auto;
  }
  .timeline h3 { margin-top: 0; }
}

@media (max-width: 767px) {
  .hero, .section { padding: 40px 16px; }
  .sheet { box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.22); }
}
</style>