import { Header, Footer } from '@/components/layout';
import SignUpForm from './SignUpForm';

export default function SignUpPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <SignUpForm />
      <Footer minimal />
    </div>
  );
}
