import { useState } from 'react';
import toast from 'react-hot-toast';
import { Zap, Loader2, CheckCircle, Users, Building2 } from 'lucide-react';
import { apiService } from '../services/api';
import { getErrorMessage } from '../utils/errorHandler';
import Modal from './Modal';

function QuickOnboard({ isOpen, onClose, onSuccess }) {
  const [companyUrl, setCompanyUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState('idle'); // idle, fetching, finding, creating, success

  const stepMessages = {
    fetching: 'Fetching company data...',
    finding: 'Finding executives...',
    creating: 'Creating records...',
  };

  const handleOnboard = async (e) => {
    e.preventDefault();

    if (!companyUrl.trim()) {
      toast.error('Please enter a company URL');
      return;
    }

    setLoading(true);
    setStep('fetching');

    try {
      // Step 1: Fetch company data
      await new Promise(resolve => setTimeout(resolve, 800)); // Small delay for UX
      setStep('finding');

      // Step 2: Find executives
      await new Promise(resolve => setTimeout(resolve, 800));
      setStep('creating');

      // Step 3: Create records
      const result = await apiService.onboardCompany(companyUrl);

      setStep('success');

      // Show success message
      toast.success(result.message);

      // Wait a bit before closing
      setTimeout(() => {
        onSuccess(result);
        handleClose();
      }, 1500);

    } catch (error) {
      console.error('Onboarding error:', error);
      const errorMessage = getErrorMessage(error, 'Failed to onboard company. Please check the URL and try again.');
      toast.error(errorMessage);
      setStep('idle');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setCompanyUrl('');
    setStep('idle');
    setLoading(false);
    onClose();
  };

  return (
    <Modal isOpen={isOpen} onClose={handleClose} title="Quick Onboard">
      <form onSubmit={handleOnboard} className="space-y-6">
        {/* Header */}
        <div className="text-center pb-2">
          <div className="inline-flex items-center justify-center w-12 h-12 bg-gradient-to-r from-purple-100 to-indigo-100 rounded-full mb-3">
            <Zap className="text-purple-600" size={24} />
          </div>
          <p className="text-sm text-gray-600">
            Paste a company website and we'll automatically import company data and executives
          </p>
        </div>

        {/* Input */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Company Website
          </label>
          <input
            type="text"
            placeholder="e.g., stripe.com, openai.com, anthropic.com"
            value={companyUrl}
            onChange={(e) => setCompanyUrl(e.target.value)}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent text-lg"
            disabled={loading}
            required
            autoFocus
          />
          <p className="mt-2 text-xs text-gray-500">
            You can paste the full URL (https://company.com) or just the domain (company.com)
          </p>
        </div>

        {/* Progress Steps */}
        {loading && (
          <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
            <div className="flex items-center gap-3">
              <Loader2 className="text-purple-600 animate-spin" size={20} />
              <div className="flex-1">
                <p className="text-sm font-medium text-purple-900">
                  {stepMessages[step] || 'Processing...'}
                </p>
                <div className="mt-2 bg-purple-200 rounded-full h-1.5 overflow-hidden">
                  <div
                    className="bg-purple-600 h-full transition-all duration-500 ease-out"
                    style={{
                      width: step === 'fetching' ? '33%' : step === 'finding' ? '66%' : '100%'
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Success State */}
        {step === 'success' && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center gap-3">
              <CheckCircle className="text-green-600" size={20} />
              <p className="text-sm font-medium text-green-900">
                Successfully imported! Redirecting...
              </p>
            </div>
          </div>
        )}

        {/* Features List */}
        {!loading && step === 'idle' && (
          <div className="bg-gray-50 rounded-lg p-4 space-y-2">
            <p className="text-xs font-medium text-gray-700 mb-3">What we'll import:</p>
            <div className="flex items-start gap-2">
              <Building2 className="text-gray-500 mt-0.5" size={14} />
              <div>
                <p className="text-xs font-medium text-gray-700">Company Information</p>
                <p className="text-xs text-gray-500">Name, industry, size, description</p>
              </div>
            </div>
            <div className="flex items-start gap-2">
              <Users className="text-gray-500 mt-0.5" size={14} />
              <div>
                <p className="text-xs font-medium text-gray-700">Executive Team</p>
                <p className="text-xs text-gray-500">C-suite executives and VPs with LinkedIn profiles</p>
              </div>
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3 pt-4">
          <button
            type="submit"
            disabled={loading}
            className="flex-1 flex items-center justify-center gap-2 bg-gradient-to-r from-purple-600 to-indigo-600 text-white py-3 px-4 rounded-lg hover:from-purple-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all transform hover:scale-105 shadow-md font-medium"
          >
            {loading ? (
              <>
                <Loader2 className="animate-spin" size={18} />
                Importing...
              </>
            ) : (
              <>
                <Zap size={18} />
                Import Company
              </>
            )}
          </button>
          <button
            type="button"
            onClick={handleClose}
            disabled={loading}
            className="px-4 py-3 text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
        </div>
      </form>
    </Modal>
  );
}

export default QuickOnboard;
