import { Header, Footer } from '@/components/layout';
import LoginForm from './LoginForm';

export default function LoginPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <LoginForm />
      <Footer minimal />
    </div>
  );
}
