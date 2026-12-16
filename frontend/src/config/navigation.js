export const ROLE_NAVIGATION = {
  admin: {
    roleLabel: 'Admin Portal',
    homePath: '/admin/dashboard',
    items: [
      { label: 'Dashboard', to: '/admin/dashboard', icon: 'dashboard' },
      { label: 'Courses', to: '/admin/courses', icon: 'courses' },
      { label: 'Examinations', to: '/admin/examinations', icon: 'exams' },
      { label: 'Rubrics', to: '/admin/rubrics', icon: 'rubrics' },
      { label: 'Examiners', to: '/admin/examiners', icon: 'examiners' },
      { label: 'Registered Students', to: '/admin/registered-students', icon: 'students' },
      { label: 'Bookings', to: '/admin/bookings', icon: 'bookings' },
      { label: 'Examination Slots', to: '/admin/slots', icon: 'slots' },
      { label: 'History', to: '/admin/history', icon: 'history' }
    ]
  },
  student: {
    roleLabel: 'Student Portal',
    homePath: '/student/dashboard',
    items: [
      { label: 'Dashboard', to: '/student/dashboard', icon: 'dashboard' },
      { label: 'Available Examinations', to: '/student/examinations', icon: 'exams' },
      { label: 'My Bookings', to: '/student/bookings', icon: 'bookings' },
      { label: 'Examination History', to: '/student/history', icon: 'history' },
      { label: 'Results & Feedback', to: '/student/results', icon: 'rubrics' },
      { label: 'My Profile', to: '/student/profile', icon: 'students' }
    ]
  },
  examiner: {
    roleLabel: 'Examiner Portal',
    homePath: '/examiner/dashboard',
    items: [
      { label: 'Dashboard', to: '/examiner/dashboard', icon: 'dashboard' },
      { label: 'Slot Management', to: '/examiner/slots', icon: 'slots' },
      { label: 'Booked Students', to: '/examiner/booked-students', icon: 'students' }
    ]
  }
}
