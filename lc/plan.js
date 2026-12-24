'use strict'
// Study plan. Two phases:
//   Break (start date through Jan 12, 2027): about 90 minutes a day in two 45 minute sessions.
//     Morning: lesson + guided problems. Afternoon: solo practice + review.
//   School (from Jan 13, 2027): 45 minutes a day, 7 days a week, one week per topic group:
//     Mon/Tue new topic (lesson + guided), Wed/Thu practice, Fri a harder problem,
//     Sat a 30 minute timed mock (2 problems) + review, Sun light review (redo missed problems, no new topic).
// Topics are used in roadmap order. Whatever the break doesn't reach moves into the school weeks.

;(() => {
  const SCHOOL_START = '2027-01-13'
  const DEFAULT_START = '2026-12-24'

  // Break days per topic, in order (20 days from Dec 24 through Jan 12)
  const BREAK_DAYS = [
    ['python_basics', 4], ['big_o', 1], ['python_toolkit', 1], ['recursion', 1], ['bridge', 2],
    ['arrays_hashing', 4], ['two_pointers', 2], ['sliding_window', 2], ['stack', 2], ['binary_search', 1],
  ]
  // School weeks, in order. Groups whose topics were all covered over break are skipped.
  const WEEKS = [
    ['python_basics', 'bridge'], ['big_o', 'python_toolkit', 'recursion'], ['arrays_hashing', 'two_pointers'],
    ['sliding_window', 'stack', 'binary_search'], ['linked_list', 'trees'], ['heap', 'graphs', 'backtracking'],
    ['dp_1d', 'intervals', 'greedy'], ['tries', 'advanced_graphs'], ['dp_2d', 'math_geometry', 'bit_manipulation'],
  ]
  const DAY_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

  // Builds the list of break days from the start date
  function breakDays(start) {
    const end = LC.parseDate(SCHOOL_START)
    const out = []
    let d = LC.parseDate(start)
    const queue = []
    for (const [topic, n] of BREAK_DAYS) for (let i = 0; i < n; i++) queue.push({ topic, part: i + 1, of: n })
    while (d < end && queue.length) {
      out.push({ date: LC.fmtDate(d), ...queue.shift() })
      d = LC.addDays(d, 1)
    }
    return { days: out, leftover: [...new Set(queue.map((q) => q.topic))] }
  }

  LC.plan = {
    DEFAULT_START,
    SCHOOL_START,
    settings: () => LC.load('lc.plan', { start: DEFAULT_START, checks: {} }),
    saveSettings: (s) => LC.save('lc.plan', s),

    // What to do on a given date: {phase, title, topics, blocks:[{min, label, detail, link}]}
    dayFor(dateStr, helpers) {
      const s = LC.plan.settings()
      const start = s.start || DEFAULT_START
      if (dateStr < start) return { phase: 'before', title: 'The plan has not started yet', blocks: [] }
      const br = breakDays(start)
      const bd = br.days.find((x) => x.date === dateStr)
      const name = (t) => helpers.topicName(t)
      if (bd) {
        const t = bd.topic
        return {
          phase: 'Break phase (about 90 minutes)', topics: [t],
          title: `${name(t)}${bd.of > 1 ? ` (day ${bd.part} of ${bd.of})` : ''}`,
          blocks: [
            { session: 'Morning, 45 min', min: 5, label: 'Warm-up redo', detail: 'Re-solve one problem from yesterday from memory, without looking at your old code.', link: helpers.warmup() },
            { session: 'Morning, 45 min', min: 20, label: `Lesson: ${name(t)}`, detail: bd.part === 1 ? 'Read the lesson and step through every visualizer. Do the quiz.' : 'Re-read the template and the common mistakes. Step through the visualizer again and predict each step before you click Next.', link: `#/learn/${t}` },
            { session: 'Morning, 45 min', min: 20, label: 'Guided problems', detail: 'Work through the guided steps, then write the full solution yourself.', link: helpers.nextProblem([t], { guided: true }) },
            { session: 'Afternoon, 45 min', min: 35, label: 'Solo practice', detail: 'Solve the next unsolved problems in this topic, easiest first. Give each one 15 minutes before opening a hint.', link: helpers.nextProblem([t]) },
            { session: 'Afternoon, 45 min', min: 10, label: 'Review and notes', detail: 'Read the line-by-line walkthrough for anything you solved, even if you passed. Write down the pattern signal and one mistake you made.', link: '#/review' },
          ],
        }
      }
      // School phase (or after the break days run out)
      const schoolStart = dateStr >= SCHOOL_START ? SCHOOL_START : (br.days.length ? LC.fmtDate(LC.addDays(LC.parseDate(br.days[br.days.length - 1].date), 1)) : start)
      const anchor = start > schoolStart ? start : schoolStart
      const covered = new Set(br.days.map((x) => x.topic).filter((t) => !br.leftover.includes(t)))
      const weeks = WEEKS.map((w) => w.filter((t) => !covered.has(t))).filter((w) => w.length)
      // Weeks run Monday to Sunday; the first partial week counts as week 1
      const a = LC.parseDate(anchor)
      const firstMonday = LC.addDays(a, -((a.getDay() + 6) % 7))
      const d = LC.parseDate(dateStr)
      const weekIdx = Math.floor(LC.dayDiff(firstMonday, d) / 7)
      const week = weeks[weekIdx] || null
      const dow = d.getDay()
      if (!week) {
        return {
          phase: 'Ongoing review (45 minutes)', topics: [], title: 'Mixed review',
          blocks: [
            { min: 5, label: 'Warm-up redo', detail: 'Re-solve a problem you solved last week.', link: helpers.warmup() },
            { min: 35, label: 'Mixed practice', detail: 'Pick any unsolved problem. Name the pattern before you code.', link: helpers.nextProblem(null) },
            { min: 5, label: 'Notes', detail: 'Write the pattern signal and the key line of your solution.', link: '#/review' },
          ],
        }
      }
      const [A, B, C] = week
      const isLast = weekIdx === weeks.length - 1
      const label = week.map(name).join(', ')
      const common = { phase: 'School phase (45 minutes)', topics: week }
      const warm = { min: 5, label: 'Warm-up redo', detail: 'Re-solve yesterday\'s problem from memory.', link: helpers.warmup() }
      const notes = { min: 5, label: 'Notes', detail: 'Write the pattern signal, the template line you forgot, and one mistake.', link: '#/review' }
      if (dow === 1 || dow === 2) {
        const t = dow === 1 ? A : (B || A)
        const extra = dow === 2 && C ? ` and skim ${name(C)}` : ''
        return { ...common, title: `New topic: ${name(t)}${extra}`, blocks: [warm,
          { min: 15, label: `Lesson: ${name(t)}`, detail: 'Read the lesson, step through the visualizer, take the quiz.', link: `#/learn/${t}` },
          { min: 20, label: 'Guided problem', detail: 'Do the guided steps, then write the whole solution yourself.', link: helpers.nextProblem([t], { guided: true }) },
          notes] }
      }
      if (dow === 3 || dow === 4) {
        const t = dow === 3 ? A : (C || B || A)
        return { ...common, title: `Practice: ${name(t)}`, blocks: [warm,
          { min: 15, label: 'Lesson review', detail: 'Re-read the template and common mistakes, then write the template from memory.', link: `#/learn/${t}` },
          { min: 20, label: 'Practice problem', detail: 'Next unsolved Easy or Medium. Hints only after 10 minutes stuck.', link: helpers.nextProblem([t]) },
          notes] }
      }
      if (dow === 5) {
        return { ...common, title: `Harder problem: ${label}`, blocks: [warm,
          { min: 10, label: 'Review missed', detail: 'Look at what failed this week and why.', link: '#/review' },
          { min: 25, label: 'Harder problem', detail: 'A Medium or Hard from this week\'s topics. Talk out loud as if in an interview.', link: helpers.nextProblem(week, { hard: true }) },
          notes] }
      }
      if (dow === 6) {
        return { ...common, title: `Timed mock: ${label}`, blocks: [
          { min: 30, label: 'Timed mock: 2 problems in 30 minutes', detail: 'No hints, no solutions. Clarify, brute force, optimize, code, test.', link: `#/mock/${week.join(',')}` },
          { min: 15, label: 'Review the mock', detail: 'Read the solution walkthrough for both problems, even if you passed.', link: '#/review' }] }
      }
      return { ...common, title: isLast ? 'Light review + SQL review' : 'Light review day (no new topic)', blocks: [
        { min: 30, label: 'Redo missed problems', detail: 'Re-solve this week\'s problems that failed or needed the solution.', link: '#/review' },
        isLast ? { min: 15, label: 'SQL review', detail: 'One SQL problem from the data science track.', link: '#/problems?topic=sql' }
          : { min: 15, label: 'Flash review', detail: 'Re-read each lesson\'s "signals" list for this week and say the pattern out loud.', link: `#/learn/${A}` }] }
    },

    DAY_NAMES,
  }
})()
