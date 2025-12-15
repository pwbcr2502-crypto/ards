import React, { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useUserStore } from './stores/userStore';
import { RoleType } from './types/common';

// Layout
import MainLayout from './components/layout/MainLayout';

// Pages
import Login from './pages/auth/Login';
import Dashboard from './pages/dashboard';

// Datasource
import DataSourceList from './pages/datasource/List';
import CreateDataSource from './pages/datasource/Create';
import EditDataSource from './pages/datasource/Edit';

// Script
import ScriptList from './pages/script/List';
import CreateScript from './pages/script/Create';
import EditScript from './pages/script/Edit';

// Task
import TaskList from './pages/task/List';
import CreateTask from './pages/task/Create';
import EditTask from './pages/task/Edit';
import TaskDetail from './pages/task/Detail';

// Execution
import ExecutionList from './pages/execution/List';
import ExecutionDetail from './pages/execution/Detail';

// Recipient
import RecipientList from './pages/recipient/List';
import RecipientForm from './pages/recipient/Form';

// Recipient Group
import RecipientGroupList from './pages/recipient-group/List';
import RecipientGroupForm from './pages/recipient-group/Form';
import MailTemplateList from './pages/mail-template/List';
import MailTemplateForm from './pages/mail-template/Form';
import MailSenderList from './pages/mail-sender/List';
import MailSenderForm from './pages/mail-sender/Form';

// Review
import { ScriptReview, TaskReview } from './pages/review';
import AuditHistory from './pages/review/AuditHistory';

// User Management
import { UserList, UserForm } from './pages/user';
import { RoleList, MenuPermissions } from './pages/role';

// Settings
import SmtpSettings from './pages/settings/Smtp';
import SystemSettings from './pages/settings/System';

// Protected Route Component - requires authentication
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token } = useUserStore();

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

// Role Protected Route Component - requires specific role
interface RoleProtectedRouteProps {
  children: React.ReactNode;
  requiredRole: 'executor' | 'operator' | 'reviewer' | 'admin';
}

const RoleProtectedRoute: React.FC<RoleProtectedRouteProps> = ({ children, requiredRole }) => {
  const { hasRole, isAdmin } = useUserStore();

  // Admin can access everything
  if (isAdmin()) return <>{children}</>;

  // Role hierarchy mapping
  const roleHierarchy: Record<string, RoleType[]> = {
    'executor': ['executor', 'operator', 'reviewer', 'admin'],
    'operator': ['operator', 'reviewer', 'admin'],
    'reviewer': ['reviewer', 'admin'],
    'admin': ['admin'],
  };

  const allowedRoles = roleHierarchy[requiredRole] || [];
  const hasAccess = allowedRoles.some(role => hasRole(role));

  if (!hasAccess) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
};

const App: React.FC = () => {
  const { initFromStorage } = useUserStore();

  useEffect(() => {
    initFromStorage();
  }, [initFromStorage]);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />

        <Route
          path="/"
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />

          {/* Datasource Routes - Operator+ only */}
          <Route path="datasources" element={
            <RoleProtectedRoute requiredRole="operator">
              <DataSourceList />
            </RoleProtectedRoute>
          } />
          <Route path="datasources/create" element={
            <RoleProtectedRoute requiredRole="operator">
              <CreateDataSource />
            </RoleProtectedRoute>
          } />
          <Route path="datasources/edit/:id" element={
            <RoleProtectedRoute requiredRole="operator">
              <EditDataSource />
            </RoleProtectedRoute>
          } />

          {/* Script Routes - Operator+ only for create/edit */}
          <Route path="scripts" element={
            <RoleProtectedRoute requiredRole="operator">
              <ScriptList />
            </RoleProtectedRoute>
          } />
          <Route path="scripts/create" element={
            <RoleProtectedRoute requiredRole="operator">
              <CreateScript />
            </RoleProtectedRoute>
          } />
          <Route path="scripts/edit/:id" element={
            <RoleProtectedRoute requiredRole="operator">
              <EditScript />
            </RoleProtectedRoute>
          } />

          {/* Task Routes - List/Detail visible to executor+, create requires operator+ */}
          <Route path="tasks" element={
            <RoleProtectedRoute requiredRole="executor">
              <TaskList />
            </RoleProtectedRoute>
          } />
          <Route path="tasks/create" element={
            <RoleProtectedRoute requiredRole="operator">
              <CreateTask />
            </RoleProtectedRoute>
          } />
          <Route path="tasks/edit/:id" element={
            <RoleProtectedRoute requiredRole="operator">
              <EditTask />
            </RoleProtectedRoute>
          } />
          <Route path="tasks/:id" element={
            <RoleProtectedRoute requiredRole="executor">
              <TaskDetail />
            </RoleProtectedRoute>
          } />

          {/* Execution Routes */}
          <Route path="executions" element={<ExecutionList />} />
          <Route path="executions/:id" element={<ExecutionDetail />} />

          {/* Recipient Routes */}
          <Route path="recipients" element={<RecipientList />} />
          <Route path="recipients/create" element={<RecipientForm />} />
          <Route path="recipients/edit/:id" element={<RecipientForm />} />

          {/* Recipient Group Routes */}
          <Route path="recipient-groups" element={<RecipientGroupList />} />
          <Route path="recipient-groups/create" element={<RecipientGroupForm />} />
          <Route path="recipient-groups/edit/:id" element={<RecipientGroupForm />} />

          {/* Mail Sender Routes */}
          <Route path="mail-senders" element={<MailSenderList />} />
          <Route path="mail-senders/create" element={<MailSenderForm />} />
          <Route path="mail-senders/edit/:id" element={<MailSenderForm />} />

          {/* Mail Template Routes */}
          <Route path="mail-templates" element={<MailTemplateList />} />
          <Route path="mail-templates/create" element={<MailTemplateForm />} />
          <Route path="mail-templates/edit/:id" element={<MailTemplateForm />} />

          {/* Review Routes - Reviewer+ only */}
          <Route path="review/scripts" element={
            <RoleProtectedRoute requiredRole="reviewer">
              <ScriptReview />
            </RoleProtectedRoute>
          } />
          <Route path="review/tasks" element={
            <RoleProtectedRoute requiredRole="reviewer">
              <TaskReview />
            </RoleProtectedRoute>
          } />
          <Route path="review/history" element={
            <RoleProtectedRoute requiredRole="reviewer">
              <AuditHistory />
            </RoleProtectedRoute>
          } />

          {/* User Management Routes - Admin only */}
          <Route path="users" element={
            <RoleProtectedRoute requiredRole="admin">
              <UserList />
            </RoleProtectedRoute>
          } />
          <Route path="users/create" element={
            <RoleProtectedRoute requiredRole="admin">
              <UserForm />
            </RoleProtectedRoute>
          } />
          <Route path="users/edit/:id" element={
            <RoleProtectedRoute requiredRole="admin">
              <UserForm />
            </RoleProtectedRoute>
          } />
          <Route path="roles" element={
            <RoleProtectedRoute requiredRole="admin">
              <RoleList />
            </RoleProtectedRoute>
          } />
          <Route path="roles/:id/menus" element={
            <RoleProtectedRoute requiredRole="admin">
              <MenuPermissions />
            </RoleProtectedRoute>
          } />

          {/* Settings Routes - Admin only */}
          <Route path="settings" element={
            <RoleProtectedRoute requiredRole="admin">
              <Navigate to="/settings/smtp" replace />
            </RoleProtectedRoute>
          } />
          <Route path="settings/smtp" element={
            <RoleProtectedRoute requiredRole="admin">
              <SmtpSettings />
            </RoleProtectedRoute>
          } />
          <Route path="settings/system" element={
            <RoleProtectedRoute requiredRole="admin">
              <SystemSettings />
            </RoleProtectedRoute>
          } />
        </Route>

        {/* Catch all */}
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
};

export default App;
