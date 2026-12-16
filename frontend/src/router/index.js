import { createRouter, createWebHistory } from 'vue-router'

import LoginView from '@/views/auth/LoginView.vue'
import RegisterView from '@/views/auth/RegisterView.vue'

import StudentDashboard from '@/views/student/StudentDashboard.vue'

import ExaminerDashboard from '@/views/examiner/ExaminerDashboard.vue'

import AdminDashboard from '@/views/admin/AdminDashboard.vue'

import { isAuthenticated, currentUser } from '@/stores/auth'

import UnauthorizedView from '@/views/auth/UnauthorizedView.vue'

import CourseManagement from '@/views/admin/CourseManagement.vue'







const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [

    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue')

    },


    {
      path:'/login',
      component:LoginView
      
    },
    {
      path:'/register',
      component:RegisterView
    },
    {
    path: '/unauthorized',
    component: UnauthorizedView
    },
    {
      path:'/student/dashboard',
      component:StudentDashboard,
      meta:{
        requiresAuth:true,
        role:"student"
      }
    },
    {
      path:'/examiner/dashboard',
      component: ExaminerDashboard,
      meta:{
        requiresAuth:true,
        role:"examiner"
      }
    },
    {
      path:'/admin/dashboard',
      component:AdminDashboard,
      meta:{
        requiresAuth:true,
        role:"admin"
      }
    },


    {
      path: "/admin/courses",
      name: "CourseManagement",
      component: CourseManagement,
      meta: {
        requiresAuth: true,
        role: "admin"
      }

    },

    {
      path:"/admin/examinations",
      name:"Examinations",
      component: () => import("@/views/admin/ExaminationManagement.vue"),
       meta: {
        requiresAuth: true,
        role: "admin"
      }

    },

    {
      path:"/admin/rubrics",
      name:"RubricsManagement",
      component:() => import("@/views/admin/RubricManagement.vue"),
      meta: {
        requiresAuth: true,
        role: "admin"
      }
    },

    {
      path:"/admin/examiners",
      name: "ExaminerManagement",
      component:() => import("@/views/admin/ExaminerManagement.vue"),
      meta: {
        requiresAuth: true,
        role: "admin"
      }
    },

    {
      path: "/admin/registered-students",
      name: "RegisteredStudents",
      component: () => import("@/views/admin/RegisteredStudents.vue"),
      meta: {
          requiresAuth: true,
          role: "admin"
      }
    },

    {
      path: "/admin/bookings",
      name: "BookingManagement",
      component: () => import("@/views/admin/BookingManagement.vue"),
      meta: {
          requiresAuth: true,
          role: "admin"
      }
    },

    {
      path: "/admin/slots",
      name: "SlotManagement",
      component: () => import("@/views/admin/SlotManagement.vue"),
      meta: {
          requiresAuth: true,
          role: "admin"
      }
    },

    {
      path: "/admin/history",
      name: "HistoryManagement",
      component: () => import("@/views/admin/HistoryManagement.vue"),
      meta: {
          requiresAuth: true,
          role: "admin"
      }
    },

    {
    path: "/change-password",
    name : "ChangePassword",
    component: () => import("@/views/examiner/ChangePassword.vue"),
    meta: {
        requiresAuth: true,
        role: "examiner"
      }
    },

    {
      path: "/examiner/booked-students",      
      name: "ExaminerBookedStudents",
      component: () => import("@/views/examiner/BookedStudents.vue"),
      meta: {
          requiresAuth: true,
          role: "examiner"
      }
    },

    {
      path: "/examiner/evaluate/:booking_id",
      name: "EvaluateStudent",
      component: () => import("@/views/examiner/StudentEvaluation.vue"),
      meta: {
        requiresAuth: true,
        role: "examiner"
      }
    },

    {
      path: "/examiner/slots",
      name: "ExaminerSlotManagement",
      component: () => import("@/views/examiner/ExaminerSlotManagement.vue"),
      meta: {
        requiresAuth: true,
        role: "examiner"
      }
    },

    {
      path: "/student/examinations",
      name: "AvailableExaminations",
      component: () => import("@/views/student/AvailableExaminations.vue"),
      meta: {
        requiresAuth: true,
        role: "student"
      }
    },

    {
      path: "/student/bookings",
      name: "StudentBookings",
      component: () => import("@/views/student/MyBookings.vue"),
      meta: {
        requiresAuth: true,
        role: "student"
      }
    },

    {
      path: "/student/history",
      name: "StudentHistory",
      component: () => import("@/views/student/ExaminationHistory.vue"),
      meta: {
        requiresAuth: true,
        role: "student"
      }
    },

    {
      path :"/student/results",
      name: "StudentResults",
      component: () => import("@/views/student/ResultsFeedback.vue"),
      meta: {
        requiresAuth: true,
        role: "student"
      }
    },

    {
      path: "/student/profile",
      name: "StudentProfile",
      component: () => import("@/views/student/Profile.vue"),
      meta: {
        requiresAuth: true,
        role: "student"
      }
    }

        


    
  ],
})





router.beforeEach((to, from, next) => {


  if (to.meta.requiresAuth && !isAuthenticated.value) {
    return next("/login")
  }


  if (
    to.meta.requiresAuth &&
    to.meta.role !== currentUser.value?.role
  ) {
    return next("/unauthorized")
  }



  const mustChangePassword =
    currentUser.value?.role === "examiner" &&
    currentUser.value?.must_change_password

    
  if (mustChangePassword && to.path !== "/change-password") {
    return next("/change-password")
  }



  
  if (!mustChangePassword && to.path === "/change-password") {
    return next("/examiner/dashboard")
  }




  next()



})





export default router
